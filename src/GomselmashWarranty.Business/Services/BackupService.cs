using GomselmashWarranty.DataAccess.Data;
using GomselmashWarranty.Domain.Interfaces;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Logging;

namespace GomselmashWarranty.Business.Services;

/// <summary>
/// Сервис резервного копирования базы данных.
/// </summary>
public class BackupService : IBackupService
{
    private readonly ApplicationDbContext _context;
    private readonly ILogger<BackupService> _logger;

    public BackupService(ApplicationDbContext context, ILogger<BackupService> logger)
    {
        _context = context;
        _logger = logger;
    }

    public async Task<string> CreateBackupAsync(string destinationFolder)
    {
        try
        {
            if (string.IsNullOrWhiteSpace(destinationFolder))
                throw new ArgumentException("Папка назначения не задана.", nameof(destinationFolder));

            Directory.CreateDirectory(destinationFolder);

            var fileName = $"GomselmashWarranty_backup_{DateTime.Now:yyyyMMdd_HHmmss}.bak";
            var backupPath = Path.Combine(destinationFolder, fileName);

            // Получаем имя базы данных из подключения
            var dbName = _context.Database.GetDbConnection().Database;
            if (string.IsNullOrWhiteSpace(dbName))
                dbName = "GomselmashWarranty";

            // Экранируем путь и имя БД для SQL-команды
            var safePath = backupPath.Replace("'", "''");
            var safeDbName = dbName.Replace("]", "]]");

            var sql = $"BACKUP DATABASE [{safeDbName}] TO DISK = N'{safePath}' WITH INIT, FORMAT, NAME = N'GomselmashWarranty Full Backup'";

            await _context.Database.ExecuteSqlRawAsync(sql);

            _logger.LogInformation("Резервная копия базы данных создана: {BackupPath}", backupPath);
            return backupPath;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при создании резервной копии БД в папку {DestinationFolder}", destinationFolder);
            throw;
        }
    }
}
