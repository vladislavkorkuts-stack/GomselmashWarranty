using GomselmashWarranty.Domain.Enums;

namespace GomselmashWarranty.Domain.Entities;

/// <summary>
/// Пользователь системы.
/// </summary>
public class User
{
    public int Id { get; set; }

    /// <summary>Логин (уникальный).</summary>
    public string Login { get; set; } = string.Empty;

    /// <summary>Хэш пароля (BCrypt).</summary>
    public string PasswordHash { get; set; } = string.Empty;

    public string FullName { get; set; } = string.Empty;
    public UserRole Role { get; set; } = UserRole.Operator;
    public bool IsActive { get; set; } = true;

    /// <summary>Заявки, зарегистрированные пользователем.</summary>
    public ICollection<Request> RegisteredRequests { get; set; } = new List<Request>();
}
