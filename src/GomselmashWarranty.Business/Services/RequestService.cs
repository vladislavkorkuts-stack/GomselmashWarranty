using GomselmashWarranty.Domain.Entities;
using GomselmashWarranty.Domain.Enums;
using GomselmashWarranty.Domain.Interfaces;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Logging;

namespace GomselmashWarranty.Business.Services;

/// <summary>
/// Сервис управления гарантийными заявками.
/// </summary>
public class RequestService : IRequestService
{
    private readonly IUnitOfWork _unitOfWork;
    private readonly ILogger<RequestService> _logger;

    public RequestService(IUnitOfWork unitOfWork, ILogger<RequestService> logger)
    {
        _unitOfWork = unitOfWork;
        _logger = logger;
    }

    public async Task<List<Request>> GetAllAsync()
    {
        try
        {
            return await _unitOfWork.Requests.Query()
                .Include(r => r.Farm)
                .Include(r => r.Company)
                .Include(r => r.DetailASE)
                .Include(r => r.RIOEmployee)
                .Include(r => r.RegisteredBy)
                .OrderByDescending(r => r.RegistrationDate)
                .ThenByDescending(r => r.Id)
                .ToListAsync();
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при получении списка заявок.");
            throw;
        }
    }

    public async Task<List<Request>> GetFilteredAsync(DateTime? dateFrom, DateTime? dateTo,
        RequestStatus? status, int? farmId, int? companyId, string? searchText)
    {
        try
        {
            var query = _unitOfWork.Requests.Query()
                .Include(r => r.Farm)
                .Include(r => r.Company)
                .Include(r => r.DetailASE)
                .Include(r => r.RIOEmployee)
                .Include(r => r.RegisteredBy)
                .AsQueryable();

            if (dateFrom.HasValue)
            {
                var from = dateFrom.Value.Date;
                query = query.Where(r => r.RegistrationDate >= from);
            }

            if (dateTo.HasValue)
            {
                var to = dateTo.Value.Date.AddDays(1).AddTicks(-1);
                query = query.Where(r => r.RegistrationDate <= to);
            }

            if (status.HasValue)
                query = query.Where(r => r.Status == status.Value);

            if (farmId.HasValue && farmId.Value > 0)
                query = query.Where(r => r.FarmId == farmId.Value);

            if (companyId.HasValue && companyId.Value > 0)
                query = query.Where(r => r.CompanyId == companyId.Value);

            if (!string.IsNullOrWhiteSpace(searchText))
            {
                var search = searchText.Trim().ToLower();
                query = query.Where(r => r.RequestNumber.ToLower().Contains(search)
                    || r.FailureDescription.ToLower().Contains(search)
                    || (r.Farm != null && r.Farm.Name.ToLower().Contains(search))
                    || (r.Company != null && r.Company.Name.ToLower().Contains(search)));
            }

            return await query
                .OrderByDescending(r => r.RegistrationDate)
                .ThenByDescending(r => r.Id)
                .ToListAsync();
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при фильтрации заявок.");
            throw;
        }
    }

    public async Task<Request?> GetByIdAsync(int id)
    {
        try
        {
            return await _unitOfWork.Requests.GetByIdAsync(id);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при получении заявки по Id={Id}", id);
            throw;
        }
    }

    public async Task<Request?> GetByIdWithDetailsAsync(int id)
    {
        try
        {
            return await _unitOfWork.Requests.Query()
                .Include(r => r.Farm)
                .Include(r => r.Company)
                .Include(r => r.DetailASE)
                .Include(r => r.RIOEmployee)
                .Include(r => r.RegisteredBy)
                .Include(r => r.History)
                .FirstOrDefaultAsync(r => r.Id == id);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при получении заявки с деталями по Id={Id}", id);
            throw;
        }
    }

    public async Task<Request> CreateAsync(Request request, string currentUserName)
    {
        try
        {
            ValidateRequest(request);

            if (string.IsNullOrWhiteSpace(request.RequestNumber))
                request.RequestNumber = await GenerateRequestNumberAsync();

            var exists = await _unitOfWork.Requests.AnyAsync(r => r.RequestNumber == request.RequestNumber);
            if (exists)
                throw new InvalidOperationException($"Заявка с номером '{request.RequestNumber}' уже существует.");

            request.RegistrationDate = request.RegistrationDate == default ? DateTime.Now : request.RegistrationDate;

            await _unitOfWork.Requests.AddAsync(request);
            await _unitOfWork.SaveChangesAsync();

            // Запись начального статуса в историю
            var history = new RequestHistory
            {
                RequestId = request.Id,
                ChangedAt = DateTime.Now,
                ChangedBy = currentUserName,
                OldStatus = request.Status,
                NewStatus = request.Status,
                Comment = "Заявка создана."
            };
            await _unitOfWork.RequestHistories.AddAsync(history);
            await _unitOfWork.SaveChangesAsync();

            _logger.LogInformation("Создана заявка {RequestNumber} пользователем {User}", request.RequestNumber, currentUserName);
            return request;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при создании заявки.");
            throw;
        }
    }

    public async Task<Request> UpdateAsync(Request request, string currentUserName)
    {
        try
        {
            ValidateRequest(request);

            var existing = await _unitOfWork.Requests.Query()
                .FirstOrDefaultAsync(r => r.Id == request.Id);

            if (existing == null)
                throw new InvalidOperationException($"Заявка с Id={request.Id} не найдена.");

            var duplicate = await _unitOfWork.Requests.AnyAsync(r => r.RequestNumber == request.RequestNumber && r.Id != request.Id);
            if (duplicate)
                throw new InvalidOperationException($"Заявка с номером '{request.RequestNumber}' уже существует.");

            var oldStatus = existing.Status;

            existing.RequestNumber = request.RequestNumber;
            existing.FailureDate = request.FailureDate;
            existing.RegistrationDate = request.RegistrationDate;
            existing.FarmId = request.FarmId;
            existing.CompanyId = request.CompanyId;
            existing.DetailASEId = request.DetailASEId;
            existing.RIOEmployeeId = request.RIOEmployeeId;
            existing.RegisteredById = request.RegisteredById;
            existing.FailureDescription = request.FailureDescription;
            existing.EliminationDate = request.EliminationDate;
            existing.Status = request.Status;
            existing.RejectionReason = request.RejectionReason;
            existing.AttachmentPath = request.AttachmentPath;
            existing.Notes = request.Notes;

            _unitOfWork.Requests.Update(existing);

            if (oldStatus != existing.Status)
            {
                var history = new RequestHistory
                {
                    RequestId = existing.Id,
                    ChangedAt = DateTime.Now,
                    ChangedBy = currentUserName,
                    OldStatus = oldStatus,
                    NewStatus = existing.Status,
                    Comment = "Статус изменён при редактировании заявки."
                };
                await _unitOfWork.RequestHistories.AddAsync(history);
            }

            await _unitOfWork.SaveChangesAsync();
            _logger.LogInformation("Заявка {RequestNumber} обновлена пользователем {User}", existing.RequestNumber, currentUserName);
            return existing;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при обновлении заявки Id={Id}", request.Id);
            throw;
        }
    }

    public async Task DeleteAsync(int id)
    {
        try
        {
            var request = await _unitOfWork.Requests.Query()
                .Include(r => r.History)
                .FirstOrDefaultAsync(r => r.Id == id);

            if (request == null)
                throw new InvalidOperationException($"Заявка с Id={id} не найдена.");

            // История удаляется каскадно по настройке БД; удаляем явно для надёжности при отслеживаемых сущностях
            if (request.History.Count > 0)
                _unitOfWork.RequestHistories.DeleteRange(request.History);

            _unitOfWork.Requests.Delete(request);
            await _unitOfWork.SaveChangesAsync();

            _logger.LogInformation("Заявка {RequestNumber} удалена.", request.RequestNumber);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при удалении заявки Id={Id}", id);
            throw;
        }
    }

    public async Task<Request> ChangeStatusAsync(int requestId, RequestStatus newStatus, string currentUserName, string? comment = null)
    {
        try
        {
            var request = await _unitOfWork.Requests.GetByIdAsync(requestId);
            if (request == null)
                throw new InvalidOperationException($"Заявка с Id={requestId} не найдена.");

            if (newStatus == RequestStatus.Rejected && string.IsNullOrWhiteSpace(request.RejectionReason) && string.IsNullOrWhiteSpace(comment))
                throw new InvalidOperationException("При отклонении заявки необходимо указать причину отклонения.");

            var oldStatus = request.Status;
            if (oldStatus == newStatus)
                return request;

            request.Status = newStatus;
            if (newStatus == RequestStatus.Rejected && !string.IsNullOrWhiteSpace(comment))
                request.RejectionReason = comment;

            if (newStatus == RequestStatus.Completed && !request.EliminationDate.HasValue)
                request.EliminationDate = DateTime.Today;

            _unitOfWork.Requests.Update(request);

            var history = new RequestHistory
            {
                RequestId = request.Id,
                ChangedAt = DateTime.Now,
                ChangedBy = currentUserName,
                OldStatus = oldStatus,
                NewStatus = newStatus,
                Comment = comment
            };
            await _unitOfWork.RequestHistories.AddAsync(history);
            await _unitOfWork.SaveChangesAsync();

            _logger.LogInformation("Статус заявки {RequestNumber} изменён: {Old} -> {New} пользователем {User}",
                request.RequestNumber, oldStatus.ToDisplayName(), newStatus.ToDisplayName(), currentUserName);

            return request;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при смене статуса заявки Id={Id}", requestId);
            throw;
        }
    }

    public async Task<string> GenerateRequestNumberAsync()
    {
        try
        {
            var year = DateTime.Now.Year;
            var prefix = $"ЗАЯ-{year}-";

            var lastNumber = await _unitOfWork.Requests.Query()
                .Where(r => r.RequestNumber.StartsWith(prefix))
                .Select(r => r.RequestNumber)
                .OrderByDescending(n => n)
                .FirstOrDefaultAsync();

            int nextSeq = 1;
            if (!string.IsNullOrWhiteSpace(lastNumber))
            {
                var seqPart = lastNumber[prefix.Length..];
                if (int.TryParse(seqPart, out var parsed))
                    nextSeq = parsed + 1;
            }

            return $"{prefix}{nextSeq:D4}";
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при генерации номера заявки.");
            throw;
        }
    }

    public async Task<List<RequestHistory>> GetHistoryAsync(int requestId)
    {
        try
        {
            return await _unitOfWork.RequestHistories.Query()
                .Where(h => h.RequestId == requestId)
                .OrderByDescending(h => h.ChangedAt)
                .ToListAsync();
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при получении истории заявки Id={Id}", requestId);
            throw;
        }
    }

    public async Task<Dictionary<RequestStatus, int>> GetStatusStatisticsAsync()
    {
        try
        {
            var result = new Dictionary<RequestStatus, int>();
            foreach (RequestStatus status in Enum.GetValues<RequestStatus>())
            {
                var count = await _unitOfWork.Requests.CountAsync(r => r.Status == status);
                result[status] = count;
            }
            return result;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при получении статистики по статусам.");
            throw;
        }
    }

    public async Task<int> GetCountByStatusAsync(RequestStatus status)
    {
        try
        {
            return await _unitOfWork.Requests.CountAsync(r => r.Status == status);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при получении количества заявок по статусу {Status}", status);
            throw;
        }
    }

    public async Task<double> GetAverageEliminationDaysAsync()
    {
        try
        {
            var completed = await _unitOfWork.Requests.Query()
                .Where(r => r.Status == RequestStatus.Completed && r.EliminationDate.HasValue)
                .Select(r => new { r.FailureDate, r.EliminationDate })
                .ToListAsync();

            if (completed.Count == 0)
                return 0;

            return completed.Average(r => (r.EliminationDate!.Value - r.FailureDate).TotalDays);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при расчёте среднего времени устранения.");
            throw;
        }
    }

    private static void ValidateRequest(Request request)
    {
        if (request.FarmId <= 0)
            throw new ArgumentException("Не выбрано хозяйство.");
        if (request.CompanyId <= 0)
            throw new ArgumentException("Не выбрана компания.");
        if (request.DetailASEId <= 0)
            throw new ArgumentException("Не выбрана деталь АСЕ.");
        if (request.RIOEmployeeId <= 0)
            throw new ArgumentException("Не выбран сотрудник РИО.");
        if (request.RegisteredById <= 0)
            throw new ArgumentException("Не указан пользователь, зарегистрировавший заявку.");
        if (string.IsNullOrWhiteSpace(request.FailureDescription))
            throw new ArgumentException("Описание неисправности обязательно для заполнения.");
        if (request.FailureDescription.Trim().Length < 10)
            throw new ArgumentException("Описание неисправности должно содержать минимум 10 символов.");
        if (request.FailureDate.Date > DateTime.Today)
            throw new ArgumentException("Дата неисправности не может быть в будущем.");
        if (request.EliminationDate.HasValue && request.EliminationDate.Value.Date < request.FailureDate.Date)
            throw new ArgumentException("Дата устранения не может быть раньше даты неисправности.");
        if (request.Status == RequestStatus.Rejected && string.IsNullOrWhiteSpace(request.RejectionReason))
            throw new ArgumentException("При статусе \"Отклонена\" необходимо указать причину отклонения.");
    }
}
