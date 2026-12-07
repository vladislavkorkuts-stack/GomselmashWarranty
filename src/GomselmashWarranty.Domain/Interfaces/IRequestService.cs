using GomselmashWarranty.Domain.Entities;
using GomselmashWarranty.Domain.Enums;

namespace GomselmashWarranty.Domain.Interfaces;

/// <summary>
/// Интерфейс сервиса управления гарантийными заявками.
/// </summary>
public interface IRequestService
{
    Task<List<Request>> GetAllAsync();
    Task<List<Request>> GetFilteredAsync(DateTime? dateFrom, DateTime? dateTo, RequestStatus? status, int? farmId, int? companyId, string? searchText);
    Task<Request?> GetByIdAsync(int id);
    Task<Request?> GetByIdWithDetailsAsync(int id);
    Task<Request> CreateAsync(Request request, string currentUserName);
    Task<Request> UpdateAsync(Request request, string currentUserName);
    Task DeleteAsync(int id);
    Task<Request> ChangeStatusAsync(int requestId, RequestStatus newStatus, string currentUserName, string? comment = null);
    Task<string> GenerateRequestNumberAsync();
    Task<List<RequestHistory>> GetHistoryAsync(int requestId);
    Task<Dictionary<RequestStatus, int>> GetStatusStatisticsAsync();
    Task<int> GetCountByStatusAsync(RequestStatus status);
    Task<double> GetAverageEliminationDaysAsync();
}
