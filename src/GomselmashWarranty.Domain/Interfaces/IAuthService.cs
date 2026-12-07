using GomselmashWarranty.Domain.Entities;

namespace GomselmashWarranty.Domain.Interfaces;

/// <summary>
/// Интерфейс сервиса авторизации.
/// </summary>
public interface IAuthService
{
    User? CurrentUser { get; }
    bool IsAuthenticated { get; }

    /// <summary>Выполняет вход по логину и паролю.</summary>
    Task<User?> LoginAsync(string login, string password);

    /// <summary>Выполняет выход из системы.</summary>
    void Logout();

    /// <summary>Проверяет, имеет ли текущий пользователь указанную роль.</summary>
    bool IsInRole(params Enums.UserRole[] roles);
}
