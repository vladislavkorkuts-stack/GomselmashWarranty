namespace GomselmashWarranty.Domain.Entities;

/// <summary>
/// Компания-поставщик/контрагент.
/// </summary>
public class Company
{
    public int Id { get; set; }

    /// <summary>Наименование компании (уникальное).</summary>
    public string Name { get; set; } = string.Empty;

    public string? Address { get; set; }
    public string? Phone { get; set; }
    public string? Email { get; set; }

    /// <summary>Заявки, связанные с компанией.</summary>
    public ICollection<Request> Requests { get; set; } = new List<Request>();
}
