using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Design;

namespace GomselmashWarranty.DataAccess.Data;

/// <summary>
/// Фабрика контекста для инструментов EF Core (миграции).
/// </summary>
public class DesignTimeDbContextFactory : IDesignTimeDbContextFactory<ApplicationDbContext>
{
    public ApplicationDbContext CreateDbContext(string[] args)
    {
        var optionsBuilder = new DbContextOptionsBuilder<ApplicationDbContext>();
        optionsBuilder.UseSqlServer(ApplicationDbContext.DefaultConnectionString);
        return new ApplicationDbContext(optionsBuilder.Options);
    }
}
