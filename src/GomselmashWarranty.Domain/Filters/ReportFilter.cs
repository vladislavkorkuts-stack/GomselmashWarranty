using GomselmashWarranty.Domain.Enums;

namespace GomselmashWarranty.Domain.Filters;

/// <summary>
/// Фильтр для формирования отчётов.
/// </summary>
public class ReportFilter
{
    public DateTime? DateFrom { get; set; }
    public DateTime? DateTo { get; set; }
    public RequestStatus? Status { get; set; }
    public int? FarmId { get; set; }
    public int? CompanyId { get; set; }
}
