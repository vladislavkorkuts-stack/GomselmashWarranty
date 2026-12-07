namespace GomselmashWarranty.Domain.Enums;

/// <summary>
/// Методы расширения для преобразования перечислений в отображаемые строки.
/// </summary>
public static class EnumExtensions
{
    public static string ToDisplayName(this RequestStatus status) => status switch
    {
        RequestStatus.New => "Новая",
        RequestStatus.InWork => "В работе",
        RequestStatus.Approved => "Одобрена",
        RequestStatus.Rejected => "Отклонена",
        RequestStatus.Completed => "Выполнена",
        _ => status.ToString()
    };

    public static RequestStatus ParseRequestStatus(string value) => value switch
    {
        "Новая" => RequestStatus.New,
        "В работе" => RequestStatus.InWork,
        "Одобрена" => RequestStatus.Approved,
        "Отклонена" => RequestStatus.Rejected,
        "Выполнена" => RequestStatus.Completed,
        _ => Enum.TryParse<RequestStatus>(value, true, out var result) ? result : RequestStatus.New
    };

    public static string ToDisplayName(this UserRole role) => role switch
    {
        UserRole.Admin => "Администратор",
        UserRole.Manager => "Менеджер",
        UserRole.Operator => "Оператор",
        _ => role.ToString()
    };
}
