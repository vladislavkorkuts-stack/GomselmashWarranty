using GomselmashWarranty.Domain.Filters;
using GomselmashWarranty.Domain.Interfaces;
using Microsoft.Extensions.Logging;

namespace GomselmashWarranty.Business.Services;

/// <summary>
/// Фасад сервиса формирования отчётов.
/// </summary>
public class ReportService : IReportService
{
    private readonly WordReportService _wordReportService;
    private readonly ExcelReportService _excelReportService;
    private readonly ILogger<ReportService> _logger;

    public ReportService(WordReportService wordReportService, ExcelReportService excelReportService, ILogger<ReportService> logger)
    {
        _wordReportService = wordReportService;
        _excelReportService = excelReportService;
        _logger = logger;
    }

    public async Task<string> GenerateRequestWordAsync(int requestId, string outputPath)
    {
        _logger.LogInformation("Запуск формирования Word-отчёта для заявки Id={RequestId}", requestId);
        return await _wordReportService.GenerateRequestWordAsync(requestId, outputPath);
    }

    public async Task<string> GenerateRequestsExcelAsync(ReportFilter filter, string outputPath)
    {
        _logger.LogInformation("Запуск формирования Excel-отчёта.");
        return await _excelReportService.GenerateRequestsExcelAsync(filter, outputPath);
    }
}
