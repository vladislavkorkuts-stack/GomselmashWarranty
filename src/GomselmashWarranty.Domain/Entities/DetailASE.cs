namespace GomselmashWarranty.Domain.Entities;

/// <summary>
/// Деталь/агрегат АСЕ (агрегатно-сборочная единица).
/// </summary>
public class DetailASE
{
    public int Id { get; set; }

    /// <summary>Код детали (уникальный).</summary>
    public string Code { get; set; } = string.Empty;

    public string Name { get; set; } = string.Empty;
    public string? Category { get; set; }

    /// <summary>Заявки, связанные с деталью.</summary>
    public ICollection<Request> Requests { get; set; } = new List<Request>();
}
