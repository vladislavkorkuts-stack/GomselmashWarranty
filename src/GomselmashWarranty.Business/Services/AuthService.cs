using GomselmashWarranty.Domain.Entities;
using GomselmashWarranty.Domain.Enums;
using GomselmashWarranty.Domain.Interfaces;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging;

namespace GomselmashWarranty.Business.Services;

/// <summary>
/// Сервис авторизации пользователей.
/// </summary>
public class AuthService : IAuthService
{
    private readonly IServiceScopeFactory _scopeFactory;
    private readonly ILogger<AuthService> _logger;

    public User? CurrentUser { get; private set; }
    public bool IsAuthenticated => CurrentUser != null;

    public AuthService(IServiceScopeFactory scopeFactory, ILogger<AuthService> logger)
    {
        _scopeFactory = scopeFactory;
        _logger = logger;
    }

    public async Task<User?> LoginAsync(string login, string password)
    {
        try
        {
            if (string.IsNullOrWhiteSpace(login) || string.IsNullOrWhiteSpace(password))
            {
                _logger.LogWarning("Попытка входа с пустым логином или паролем.");
                return null;
            }

            using var scope = _scopeFactory.CreateScope();
            var unitOfWork = scope.ServiceProvider.GetRequiredService<IUnitOfWork>();

            var user = await unitOfWork.Users.FirstOrDefaultAsync(u => u.Login == login);

            if (user == null)
            {
                _logger.LogWarning("Попытка входа с несуществующим логином: {Login}", login);
                return null;
            }

            if (!user.IsActive)
            {
                _logger.LogWarning("Попытка входа заблокированного пользователя: {Login}", login);
                return null;
            }

            bool passwordValid = BCrypt.Net.BCrypt.Verify(password, user.PasswordHash);
            if (!passwordValid)
            {
                _logger.LogWarning("Неверный пароль для пользователя: {Login}", login);
                return null;
            }

            CurrentUser = user;
            _logger.LogInformation("Пользователь {Login} ({FullName}) успешно вошёл в систему.", user.Login, user.FullName);
            return user;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при авторизации пользователя {Login}", login);
            throw;
        }
    }

    public void Logout()
    {
        if (CurrentUser != null)
        {
            _logger.LogInformation("Пользователь {Login} вышел из системы.", CurrentUser.Login);
            CurrentUser = null;
        }
    }

    public bool IsInRole(params UserRole[] roles)
    {
        return CurrentUser != null && roles.Contains(CurrentUser.Role);
    }
}
