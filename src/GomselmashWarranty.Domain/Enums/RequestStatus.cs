namespace GomselmashWarranty.Domain.Enums;

/// <summary>
/// Статусы гарантийной заявки.
/// </summary>
public enum RequestStatus
{
    New = 0,        // Новая
    InWork = 1,     // В работе
    Approved = 2,   // Одобрена
    Rejected = 3,   // Отклонена
    Completed = 4   // Выполнена
}
