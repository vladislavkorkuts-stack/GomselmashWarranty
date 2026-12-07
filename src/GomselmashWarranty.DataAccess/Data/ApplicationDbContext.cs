using GomselmashWarranty.Domain.Entities;
using GomselmashWarranty.Domain.Enums;
using Microsoft.EntityFrameworkCore;

namespace GomselmashWarranty.DataAccess.Data;

/// <summary>
/// Контекст базы данных приложения.
/// </summary>
public class ApplicationDbContext : DbContext
{
    public const string DefaultConnectionString =
        "Server=(localdb)\\MSSQLLocalDB;Database=GomselmashWarranty;Trusted_Connection=True;TrustServerCertificate=True;";

    public DbSet<Company> Companies => Set<Company>();
    public DbSet<Farm> Farms => Set<Farm>();
    public DbSet<DetailASE> DetailsASE => Set<DetailASE>();
    public DbSet<RIOEmployee> RIOEmployees => Set<RIOEmployee>();
    public DbSet<User> Users => Set<User>();
    public DbSet<Request> Requests => Set<Request>();
    public DbSet<RequestHistory> RequestHistories => Set<RequestHistory>();

    public ApplicationDbContext(DbContextOptions<ApplicationDbContext> options)
        : base(options)
    {
    }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        ConfigureCompany(modelBuilder);
        ConfigureFarm(modelBuilder);
        ConfigureDetailASE(modelBuilder);
        ConfigureRIOEmployee(modelBuilder);
        ConfigureUser(modelBuilder);
        ConfigureRequest(modelBuilder);
        ConfigureRequestHistory(modelBuilder);
    }

    private static void ConfigureCompany(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Company>(entity =>
        {
            entity.ToTable("Companies");
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Name).IsRequired().HasMaxLength(200);
            entity.HasIndex(e => e.Name).IsUnique();
            entity.Property(e => e.Address).HasMaxLength(500);
            entity.Property(e => e.Phone).HasMaxLength(50);
            entity.Property(e => e.Email).HasMaxLength(200);
        });
    }

    private static void ConfigureFarm(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Farm>(entity =>
        {
            entity.ToTable("Farms");
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Name).IsRequired().HasMaxLength(200);
            entity.HasIndex(e => e.Name).IsUnique();
            entity.Property(e => e.Address).HasMaxLength(500);
            entity.Property(e => e.ContactPerson).HasMaxLength(200);
            entity.Property(e => e.Phone).HasMaxLength(50);
        });
    }

    private static void ConfigureDetailASE(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<DetailASE>(entity =>
        {
            entity.ToTable("DetailsASE");
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Code).IsRequired().HasMaxLength(100);
            entity.HasIndex(e => e.Code).IsUnique();
            entity.Property(e => e.Name).IsRequired().HasMaxLength(300);
            entity.Property(e => e.Category).HasMaxLength(200);
        });
    }

    private static void ConfigureRIOEmployee(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<RIOEmployee>(entity =>
        {
            entity.ToTable("RIOEmployees");
            entity.HasKey(e => e.Id);
            entity.Property(e => e.TabNumber).IsRequired().HasMaxLength(50);
            entity.HasIndex(e => e.TabNumber).IsUnique();
            entity.Property(e => e.FullName).IsRequired().HasMaxLength(300);
            entity.Property(e => e.Position).HasMaxLength(200);
            entity.Property(e => e.Phone).HasMaxLength(50);
        });
    }

    private static void ConfigureUser(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<User>(entity =>
        {
            entity.ToTable("Users");
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Login).IsRequired().HasMaxLength(100);
            entity.HasIndex(e => e.Login).IsUnique();
            entity.Property(e => e.PasswordHash).IsRequired().HasMaxLength(500);
            entity.Property(e => e.FullName).IsRequired().HasMaxLength(300);
            entity.Property(e => e.Role)
                .HasConversion<string>()
                .IsRequired()
                .HasMaxLength(50);
            entity.Property(e => e.IsActive).IsRequired().HasDefaultValue(true);
        });
    }

    private static void ConfigureRequest(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Request>(entity =>
        {
            entity.ToTable("Requests");
            entity.HasKey(e => e.Id);
            entity.Property(e => e.RequestNumber).IsRequired().HasMaxLength(50);
            entity.HasIndex(e => e.RequestNumber).IsUnique();
            entity.Property(e => e.FailureDate).IsRequired();
            entity.Property(e => e.RegistrationDate).IsRequired();
            entity.Property(e => e.FailureDescription).IsRequired().HasMaxLength(2000);
            entity.Property(e => e.EliminationDate);
            entity.Property(e => e.Status)
                .HasConversion<string>()
                .IsRequired()
                .HasMaxLength(50);
            entity.Property(e => e.RejectionReason).HasMaxLength(1000);
            entity.Property(e => e.AttachmentPath).HasMaxLength(1000);
            entity.Property(e => e.Notes).HasMaxLength(2000);

            // Связи с запретом каскадного удаления
            entity.HasOne(e => e.Farm)
                .WithMany(f => f.Requests)
                .HasForeignKey(e => e.FarmId)
                .OnDelete(DeleteBehavior.Restrict);

            entity.HasOne(e => e.Company)
                .WithMany(c => c.Requests)
                .HasForeignKey(e => e.CompanyId)
                .OnDelete(DeleteBehavior.Restrict);

            entity.HasOne(e => e.DetailASE)
                .WithMany(d => d.Requests)
                .HasForeignKey(e => e.DetailASEId)
                .OnDelete(DeleteBehavior.Restrict);

            entity.HasOne(e => e.RIOEmployee)
                .WithMany(r => r.Requests)
                .HasForeignKey(e => e.RIOEmployeeId)
                .OnDelete(DeleteBehavior.Restrict);

            entity.HasOne(e => e.RegisteredBy)
                .WithMany(u => u.RegisteredRequests)
                .HasForeignKey(e => e.RegisteredById)
                .OnDelete(DeleteBehavior.Restrict);

            entity.HasIndex(e => e.Status);
            entity.HasIndex(e => e.FailureDate);
            entity.HasIndex(e => e.RegistrationDate);
        });
    }

    private static void ConfigureRequestHistory(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<RequestHistory>(entity =>
        {
            entity.ToTable("RequestHistories");
            entity.HasKey(e => e.Id);
            entity.Property(e => e.ChangedAt).IsRequired();
            entity.Property(e => e.ChangedBy).IsRequired().HasMaxLength(300);
            entity.Property(e => e.OldStatus)
                .HasConversion<string>()
                .IsRequired()
                .HasMaxLength(50);
            entity.Property(e => e.NewStatus)
                .HasConversion<string>()
                .IsRequired()
                .HasMaxLength(50);
            entity.Property(e => e.Comment).HasMaxLength(1000);

            // История принадлежит заявке; при удалении заявки история удаляется каскадно
            entity.HasOne(e => e.Request)
                .WithMany(r => r.History)
                .HasForeignKey(e => e.RequestId)
                .OnDelete(DeleteBehavior.Cascade);

            entity.HasIndex(e => e.RequestId);
            entity.HasIndex(e => e.ChangedAt);
        });
    }
}
