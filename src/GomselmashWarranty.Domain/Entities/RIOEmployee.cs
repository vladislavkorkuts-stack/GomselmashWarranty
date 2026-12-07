namespace GomselmashWarranty.Domain.Entities;

/// <summary>
/// Сотрудник РИО (ремонтно-инженерного отдела).
/// </summary>
public class RIOEmployee
{
    public int Id { get; set; }

    /// <summary>Табельный номер (уникальный).</summary>
    public string TabNumber { get; set; } = string.Empty;

    public string FullName { get; set; } = string.Empty;
    public string? Position { get; set; }
    public string? Phone { get; set; }

    /// <summary>Заявки, закреплённые за сотрудником.</summary>
    public ICollection<Request> Requests { get; set; } = new List<Request>();
}
