using GomselmashWarranty.Domain.Filters;

namespace GomselmashWarranty.Domain.Interfaces;

/// <summary>
/// Интерфейс сервиса формирования отчётов.
/// </summary>
public interface IReportService
{
    /// <summary>Формирует печатную форму заявки в формате Word (.docx).</summary>
    Task<string> GenerateRequestWordAsync(int requestId, string outputPath);

    /// <summary>Формирует отчёт по заявкам в формате Excel (.xlsx).</summary>
    Task<string> GenerateRequestsExcelAsync(ReportFilter filter, string outputPath);
}
