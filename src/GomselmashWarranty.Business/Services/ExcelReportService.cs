using ClosedXML.Excel;
using GomselmashWarranty.Domain.Enums;
using GomselmashWarranty.Domain.Filters;
using GomselmashWarranty.Domain.Interfaces;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Logging;

namespace GomselmashWarranty.Business.Services;

/// <summary>
/// Сервис формирования отчётов Excel.
/// </summary>
public class ExcelReportService
{
    private readonly IUnitOfWork _unitOfWork;
    private readonly ILogger<ExcelReportService> _logger;

    public ExcelReportService(IUnitOfWork unitOfWork, ILogger<ExcelReportService> logger)
    {
        _unitOfWork = unitOfWork;
        _logger = logger;
    }

    public async Task<string> GenerateRequestsExcelAsync(ReportFilter filter, string outputPath)
    {
        try
        {
            var requests = await LoadRequestsAsync(filter);

            var directory = Path.GetDirectoryName(outputPath);
            if (!string.IsNullOrWhiteSpace(directory))
                Directory.CreateDirectory(directory);

            if (File.Exists(outputPath))
                File.Delete(outputPath);

            using var workbook = new XLWorkbook();

            CreateRequestsSheet(workbook, requests, filter);
            CreateStatisticsSheet(workbook, requests);
            CreateChartsSheet(workbook, requests);

            workbook.SaveAs(outputPath);

            _logger.LogInformation("Сформирован Excel-отчёт: {Path}. Заявок: {Count}", outputPath, requests.Count);
            return outputPath;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при формировании Excel-отчёта.");
            throw;
        }
    }

    private async Task<List<Domain.Entities.Request>> LoadRequestsAsync(ReportFilter filter)
    {
        var query = _unitOfWork.Requests.Query()
            .Include(r => r.Farm)
            .Include(r => r.Company)
            .Include(r => r.DetailASE)
            .Include(r => r.RIOEmployee)
            .Include(r => r.RegisteredBy)
            .AsQueryable();

        if (filter.DateFrom.HasValue)
            query = query.Where(r => r.RegistrationDate >= filter.DateFrom.Value.Date);
        if (filter.DateTo.HasValue)
            query = query.Where(r => r.RegistrationDate <= filter.DateTo.Value.Date.AddDays(1).AddTicks(-1));
        if (filter.Status.HasValue)
            query = query.Where(r => r.Status == filter.Status.Value);
        if (filter.FarmId.HasValue && filter.FarmId.Value > 0)
            query = query.Where(r => r.FarmId == filter.FarmId.Value);
        if (filter.CompanyId.HasValue && filter.CompanyId.Value > 0)
            query = query.Where(r => r.CompanyId == filter.CompanyId.Value);

        return await query.OrderByDescending(r => r.RegistrationDate).ThenByDescending(r => r.Id).ToListAsync();
    }

    private static void CreateRequestsSheet(XLWorkbook workbook, List<Domain.Entities.Request> requests, ReportFilter filter)
    {
        var ws = workbook.Worksheets.Add("Заявки");

        // Информация о фильтрах
        ws.Cell(1, 1).Value = "Отчёт по гарантийным заявкам ОАО \"Гомсельмаш\"";
        ws.Cell(1, 1).Style.Font.Bold = true;
        ws.Cell(1, 1).Style.Font.FontSize = 16;
        ws.Range(1, 1, 1, 12).Merge();

        ws.Cell(2, 1).Value = $"Период: {(filter.DateFrom.HasValue ? filter.DateFrom.Value.ToString("dd.MM.yyyy") : "—")} — {(filter.DateTo.HasValue ? filter.DateTo.Value.ToString("dd.MM.yyyy") : "—")}";
        ws.Cell(3, 1).Value = $"Статус: {(filter.Status.HasValue ? filter.Status.Value.ToDisplayName() : "Все")}";
        ws.Cell(3, 4).Value = $"Дата формирования: {DateTime.Now:dd.MM.yyyy HH:mm}";

        int headerRow = 5;
        string[] headers =
        [
            "№", "Номер заявки", "Дата неисправности", "Дата регистрации", "Хозяйство",
            "Компания", "Деталь АСЕ", "Сотрудник РИО", "Статус",
            "Дата устранения", "Дней на устранение", "Описание"
        ];

        for (int i = 0; i < headers.Length; i++)
        {
            var cell = ws.Cell(headerRow, i + 1);
            cell.Value = headers[i];
            cell.Style.Font.Bold = true;
            cell.Style.Fill.BackgroundColor = XLColor.FromHtml("#4472C4");
            cell.Style.Font.FontColor = XLColor.White;
            cell.Style.Alignment.Horizontal = XLAlignmentHorizontalValues.Center;
            cell.Style.Border.OutsideBorder = XLBorderStyleValues.Thin;
        }

        for (int i = 0; i < requests.Count; i++)
        {
            var r = requests[i];
            int row = headerRow + 1 + i;
            ws.Cell(row, 1).Value = i + 1;
            ws.Cell(row, 2).Value = r.RequestNumber;
            ws.Cell(row, 3).Value = r.FailureDate.ToString("dd.MM.yyyy");
            ws.Cell(row, 4).Value = r.RegistrationDate.ToString("dd.MM.yyyy");
            ws.Cell(row, 5).Value = r.Farm?.Name ?? "";
            ws.Cell(row, 6).Value = r.Company?.Name ?? "";
            ws.Cell(row, 7).Value = r.DetailASE != null ? $"{r.DetailASE.Code} — {r.DetailASE.Name}" : "";
            ws.Cell(row, 8).Value = r.RIOEmployee?.FullName ?? "";
            ws.Cell(row, 9).Value = r.Status.ToDisplayName();
            ws.Cell(row, 10).Value = r.EliminationDate?.ToString("dd.MM.yyyy") ?? "";
            ws.Cell(row, 11).Value = r.EliminationDate.HasValue
                ? (r.EliminationDate.Value - r.FailureDate).Days
                : "";
            ws.Cell(row, 12).Value = r.FailureDescription;

            // Зебра
            if (i % 2 == 1)
            {
                ws.Range(row, 1, row, headers.Length).Style.Fill.BackgroundColor = XLColor.FromHtml("#D6DCE4");
            }

            ws.Range(row, 1, row, headers.Length).Style.Border.OutsideBorder = XLBorderStyleValues.Thin;
            ws.Range(row, 1, row, headers.Length).Style.Border.InsideBorder = XLBorderStyleValues.Thin;
        }

        // Автофильтр и закрепление шапки
        var lastRow = Math.Max(headerRow + 1, headerRow + requests.Count);
        var tableRange = ws.Range(headerRow, 1, lastRow, headers.Length);
        tableRange.SetAutoFilter();
        ws.SheetView.FreezeRows(headerRow);

        ws.Columns().AdjustToContents(1, 50);
        // Ограничение ширины для описания
        if (ws.Column(12).Width > 60) ws.Column(12).Width = 60;
    }

    private static void CreateStatisticsSheet(XLWorkbook workbook, List<Domain.Entities.Request> requests)
    {
        var ws = workbook.Worksheets.Add("Статистика");

        ws.Cell(1, 1).Value = "Статистика по гарантийным заявкам";
        ws.Cell(1, 1).Style.Font.Bold = true;
        ws.Cell(1, 1).Style.Font.FontSize = 16;
        ws.Range(1, 1, 1, 5).Merge();

        int total = requests.Count;
        int completed = requests.Count(r => r.Status == RequestStatus.Completed);
        double completionPercent = total == 0 ? 0 : (double)completed / total * 100.0;
        var completedWithDates = requests.Where(r => r.Status == RequestStatus.Completed && r.EliminationDate.HasValue).ToList();
        double avgDays = completedWithDates.Count == 0 ? 0 : completedWithDates.Average(r => (r.EliminationDate!.Value - r.FailureDate).TotalDays);

        ws.Cell(3, 1).Value = "Общий показатель";
        ws.Cell(3, 2).Value = "Значение";
        StyleHeaderRow(ws, 3, 1, 2);

        ws.Cell(4, 1).Value = "Всего заявок";
        ws.Cell(4, 2).Value = total;
        ws.Cell(5, 1).Value = "Выполнено заявок";
        ws.Cell(5, 2).Value = completed;
        ws.Cell(6, 1).Value = "Процент выполнения";
        ws.Cell(6, 2).Value = $"{completionPercent:F1}%";
        ws.Cell(7, 1).Value = "Среднее время устранения (дней)";
        ws.Cell(7, 2).Value = $"{avgDays:F1}";

        // По статусам
        ws.Cell(9, 1).Value = "Статус";
        ws.Cell(9, 2).Value = "Количество";
        ws.Cell(9, 3).Value = "Процент";
        StyleHeaderRow(ws, 9, 1, 3);

        int row = 10;
        foreach (RequestStatus status in Enum.GetValues<RequestStatus>())
        {
            int count = requests.Count(r => r.Status == status);
            double pct = total == 0 ? 0 : (double)count / total * 100.0;
            ws.Cell(row, 1).Value = status.ToDisplayName();
            ws.Cell(row, 2).Value = count;
            ws.Cell(row, 3).Value = $"{pct:F1}%";
            if ((row - 10) % 2 == 1)
                ws.Range(row, 1, row, 3).Style.Fill.BackgroundColor = XLColor.FromHtml("#D6DCE4");
            row++;
        }

        // Сводка по компаниям
        row += 1;
        ws.Cell(row, 1).Value = "Компания";
        ws.Cell(row, 2).Value = "Количество заявок";
        ws.Cell(row, 3).Value = "Выполнено";
        ws.Cell(row, 4).Value = "Процент выполнения";
        StyleHeaderRow(ws, row, 1, 4);
        int companyHeaderRow = row;
        row++;

        var byCompany = requests
            .GroupBy(r => r.Company?.Name ?? "Не указана")
            .Select(g => new
            {
                Name = g.Key,
                Count = g.Count(),
                Completed = g.Count(x => x.Status == RequestStatus.Completed)
            })
            .OrderByDescending(x => x.Count)
            .ToList();

        foreach (var c in byCompany)
        {
            double pct = c.Count == 0 ? 0 : (double)c.Completed / c.Count * 100.0;
            ws.Cell(row, 1).Value = c.Name;
            ws.Cell(row, 2).Value = c.Count;
            ws.Cell(row, 3).Value = c.Completed;
            ws.Cell(row, 4).Value = $"{pct:F1}%";
            if ((row - companyHeaderRow - 1) % 2 == 1)
                ws.Range(row, 1, row, 4).Style.Fill.BackgroundColor = XLColor.FromHtml("#D6DCE4");
            row++;
        }

        // Сводка по хозяйствам
        row += 1;
        ws.Cell(row, 1).Value = "Хозяйство";
        ws.Cell(row, 2).Value = "Количество заявок";
        ws.Cell(row, 3).Value = "Выполнено";
        ws.Cell(row, 4).Value = "Процент выполнения";
        StyleHeaderRow(ws, row, 1, 4);
        int farmHeaderRow = row;
        row++;

        var byFarm = requests
            .GroupBy(r => r.Farm?.Name ?? "Не указано")
            .Select(g => new
            {
                Name = g.Key,
                Count = g.Count(),
                Completed = g.Count(x => x.Status == RequestStatus.Completed)
            })
            .OrderByDescending(x => x.Count)
            .ToList();

        foreach (var f in byFarm)
        {
            double pct = f.Count == 0 ? 0 : (double)f.Completed / f.Count * 100.0;
            ws.Cell(row, 1).Value = f.Name;
            ws.Cell(row, 2).Value = f.Count;
            ws.Cell(row, 3).Value = f.Completed;
            ws.Cell(row, 4).Value = $"{pct:F1}%";
            if ((row - farmHeaderRow - 1) % 2 == 1)
                ws.Range(row, 1, row, 4).Style.Fill.BackgroundColor = XLColor.FromHtml("#D6DCE4");
            row++;
        }

        ws.Columns().AdjustToContents(1, 50);
    }

    private static void CreateChartsSheet(XLWorkbook workbook, List<Domain.Entities.Request> requests)
    {
        var ws = workbook.Worksheets.Add("Диаграммы");
        ws.Cell(1, 1).Value = "Диаграммы по гарантийным заявкам";
        ws.Cell(1, 1).Style.Font.Bold = true;
        ws.Cell(1, 1).Style.Font.FontSize = 16;
        ws.Range(1, 1, 1, 12).Merge();

        // --- Распределение заявок по статусам (данные + визуальная диаграмма) ---
        ws.Cell(3, 1).Value = "Распределение заявок по статусам";
        ws.Cell(3, 1).Style.Font.Bold = true;
        ws.Cell(3, 1).Style.Font.FontSize = 13;
        ws.Range(3, 1, 3, 12).Merge();

        ws.Cell(4, 1).Value = "Статус";
        ws.Cell(4, 2).Value = "Количество";
        ws.Cell(4, 3).Value = "Процент";
        ws.Cell(4, 4).Value = "Диаграмма";
        StyleHeaderRow(ws, 4, 1, 4);

        var statusColors = new Dictionary<RequestStatus, string>
        {
            { RequestStatus.New, "#2196F3" },
            { RequestStatus.InWork, "#FF9800" },
            { RequestStatus.Approved, "#4CAF50" },
            { RequestStatus.Rejected, "#F44336" },
            { RequestStatus.Completed, "#9E9E9E" }
        };

        int total = requests.Count;
        int row = 5;
        foreach (RequestStatus status in Enum.GetValues<RequestStatus>())
        {
            int count = requests.Count(r => r.Status == status);
            double pct = total == 0 ? 0 : (double)count / total * 100.0;
            ws.Cell(row, 1).Value = status.ToDisplayName();
            ws.Cell(row, 2).Value = count;
            ws.Cell(row, 3).Value = $"{pct:F1}%";

            // Визуализация доли статусами (горизонтальная диаграмма)
            DrawHorizontalBar(ws, row, 4, 8, pct, statusColors[status]);

            row++;
        }
        int statusEndRow = row - 1;

        // --- Столбчатая диаграмма по компаниям (данные + визуальная диаграмма) ---
        int companyHeaderRow = statusEndRow + 2;
        ws.Cell(companyHeaderRow, 1).Value = "Количество заявок по компаниям";
        ws.Cell(companyHeaderRow, 1).Style.Font.Bold = true;
        ws.Cell(companyHeaderRow, 1).Style.Font.FontSize = 13;
        ws.Range(companyHeaderRow, 1, companyHeaderRow, 12).Merge();

        int companyTableHeader = companyHeaderRow + 1;
        ws.Cell(companyTableHeader, 1).Value = "Компания";
        ws.Cell(companyTableHeader, 2).Value = "Количество заявок";
        ws.Cell(companyTableHeader, 3).Value = "Диаграмма";
        StyleHeaderRow(ws, companyTableHeader, 1, 3);

        var byCompany = requests
            .GroupBy(r => r.Company?.Name ?? "Не указана")
            .Select(g => new { Name = g.Key, Count = g.Count() })
            .OrderByDescending(x => x.Count)
            .ToList();

        int maxCompanyCount = byCompany.Count > 0 ? byCompany.Max(x => x.Count) : 1;
        if (maxCompanyCount == 0) maxCompanyCount = 1;

        int companyStartRow = companyTableHeader + 1;
        row = companyStartRow;
        foreach (var c in byCompany)
        {
            double pctOfMax = (double)c.Count / maxCompanyCount * 100.0;
            ws.Cell(row, 1).Value = c.Name;
            ws.Cell(row, 2).Value = c.Count;
            DrawHorizontalBar(ws, row, 3, 9, pctOfMax, "#4472C4");
            row++;
        }

        ws.Column(1).Width = 28;
        ws.Column(2).Width = 14;
        ws.Column(3).Width = 12;
        for (int c = 4; c <= 12; c++)
            ws.Column(c).Width = 4;
    }

    /// <summary>
    /// Рисует горизонтальную полосу диаграммы в ячейках.
    /// </summary>
    private static void DrawHorizontalBar(IXLWorksheet ws, int row, int startCol, int barSpan, double percent, string hexColor)
    {
        percent = Math.Clamp(percent, 0, 100);
        int totalCells = barSpan;
        double filledCells = percent / 100.0 * totalCells;

        for (int i = 0; i < totalCells; i++)
        {
            var cell = ws.Cell(row, startCol + i);
            cell.Style.Border.OutsideBorder = XLBorderStyleValues.Thin;
            cell.Style.Border.OutsideBorderColor = XLColor.FromHtml("#CCCCCC");

            if (i < filledCells)
            {
                cell.Style.Fill.BackgroundColor = XLColor.FromHtml(hexColor);
            }
            else
            {
                cell.Style.Fill.BackgroundColor = XLColor.FromHtml("#F2F2F2");
            }
        }
    }
    private static void StyleHeaderRow(IXLWorksheet ws, int row, int colStart, int colEnd)
    {
        for (int c = colStart; c <= colEnd; c++)
        {
            var cell = ws.Cell(row, c);
            cell.Style.Font.Bold = true;
            cell.Style.Fill.BackgroundColor = XLColor.FromHtml("#4472C4");
            cell.Style.Font.FontColor = XLColor.White;
            cell.Style.Alignment.Horizontal = XLAlignmentHorizontalValues.Center;
            cell.Style.Border.OutsideBorder = XLBorderStyleValues.Thin;
        }
    }
}
