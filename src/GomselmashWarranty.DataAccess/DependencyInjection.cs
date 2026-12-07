using GomselmashWarranty.DataAccess.Data;
using GomselmashWarranty.DataAccess.Repositories;
using GomselmashWarranty.Domain.Interfaces;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;

namespace GomselmashWarranty.DataAccess;

/// <summary>
/// Регистрация сервисов слоя доступа к данным.
/// </summary>
public static class DependencyInjection
{
    public static IServiceCollection AddDataAccess(this IServiceCollection services, string? connectionString = null)
    {
        var cs = string.IsNullOrWhiteSpace(connectionString)
            ? ApplicationDbContext.DefaultConnectionString
            : connectionString;

        services.AddDbContext<ApplicationDbContext>(options =>
        {
            options.UseSqlServer(cs);
        });

        services.AddScoped<IUnitOfWork, UnitOfWork>();
        services.AddScoped(typeof(IRepository<>), typeof(GenericRepository<>));

        return services;
    }
}
