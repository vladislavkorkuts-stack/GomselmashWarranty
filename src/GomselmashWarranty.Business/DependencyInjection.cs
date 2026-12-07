using GomselmashWarranty.Business.Services;
using GomselmashWarranty.Domain.Interfaces;
using Microsoft.Extensions.DependencyInjection;

namespace GomselmashWarranty.Business;

/// <summary>
/// Регистрация сервисов бизнес-логики.
/// </summary>
public static class DependencyInjection
{
    public static IServiceCollection AddBusinessServices(this IServiceCollection services)
    {
        services.AddSingleton<IAuthService, AuthService>();
        services.AddScoped<IRequestService, RequestService>();
        services.AddScoped<WordReportService>();
        services.AddScoped<ExcelReportService>();
        services.AddScoped<IReportService, ReportService>();
        services.AddSingleton<IFileService, FileService>();
        services.AddScoped<IBackupService, BackupService>();

        return services;
    }
}
