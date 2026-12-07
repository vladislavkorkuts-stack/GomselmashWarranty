using GomselmashWarranty.Domain.Enums;

namespace GomselmashWarranty.Domain.Entities;

/// <summary>
/// Гарантийная заявка.
/// </summary>
public class Request
{
    public int Id { get; set; }

    /// <summary>Номер заявки в формате "ЗАЯ-YYYY-XXXX" (уникальный).</summary>
    public string RequestNumber { get; set; } = string.Empty;

    /// <summary>Дата возникновения неисправности.</summary>
    public DateTime FailureDate { get; set; }

    /// <summary>Дата регистрации заявки.</summary>
    public DateTime RegistrationDate { get; set; }

    public int FarmId { get; set; }
    public Farm? Farm { get; set; }

    public int CompanyId { get; set; }
    public Company? Company { get; set; }

    public int DetailASEId { get; set; }
    public DetailASE? DetailASE { get; set; }

    public int RIOEmployeeId { get; set; }
    public RIOEmployee? RIOEmployee { get; set; }

    public int RegisteredById { get; set; }
    public User? RegisteredBy { get; set; }

    /// <summary>Описание неисправности.</summary>
    public string FailureDescription { get; set; } = string.Empty;

    /// <summary>Дата устранения неисправности.</summary>
    public DateTime? EliminationDate { get; set; }

    public RequestStatus Status { get; set; } = RequestStatus.New;

    /// <summary>Причина отклонения (обязательна при статусе "Отклонена").</summary>
    public string? RejectionReason { get; set; }

    /// <summary>Путь к прикреплённому файлу.</summary>
    public string? AttachmentPath { get; set; }

    public string? Notes { get; set; }

    /// <summary>История изменений статуса.</summary>
    public ICollection<RequestHistory> History { get; set; } = new List<RequestHistory>();
}
