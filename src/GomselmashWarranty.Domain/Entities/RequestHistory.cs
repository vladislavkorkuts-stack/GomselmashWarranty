using GomselmashWarranty.Domain.Enums;

namespace GomselmashWarranty.Domain.Entities;

/// <summary>
/// Запись истории изменения статуса заявки.
/// </summary>
public class RequestHistory
{
    public int Id { get; set; }

    public int RequestId { get; set; }
    public Request? Request { get; set; }

    public DateTime ChangedAt { get; set; }

    /// <summary>ФИО пользователя, выполнившего изменение.</summary>
    public string ChangedBy { get; set; } = string.Empty;

    public RequestStatus OldStatus { get; set; }
    public RequestStatus NewStatus { get; set; }

    public string? Comment { get; set; }
}
