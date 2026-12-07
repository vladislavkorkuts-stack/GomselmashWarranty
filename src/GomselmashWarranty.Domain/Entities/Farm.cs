namespace GomselmashWarranty.Domain.Entities;

/// <summary>
/// Хозяйство-потребитель техники.
/// </summary>
public class Farm
{
    public int Id { get; set; }

    /// <summary>Наименование хозяйства (уникальное).</summary>
    public string Name { get; set; } = string.Empty;

    public string? Address { get; set; }
    public string? ContactPerson { get; set; }
    public string? Phone { get; set; }

    /// <summary>Заявки, связанные с хозяйством.</summary>
    public ICollection<Request> Requests { get; set; } = new List<Request>();
}
