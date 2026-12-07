using System;
using GomselmashWarranty.DataAccess.Data;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Infrastructure;
using Microsoft.EntityFrameworkCore.Metadata;
using Microsoft.EntityFrameworkCore.Migrations;
using Microsoft.EntityFrameworkCore.Storage.ValueConversion;

#nullable disable

namespace GomselmashWarranty.DataAccess.Migrations
{
    [DbContext(typeof(ApplicationDbContext))]
    [Migration("20261125000000_InitialCreate")]
    partial class InitialCreate
    {
        /// <inheritdoc />
        protected override void BuildTargetModel(ModelBuilder modelBuilder)
        {
#pragma warning disable 612, 618
            modelBuilder
                .HasAnnotation("ProductVersion", "10.0.0")
                .HasAnnotation("Relational:MaxIdentifierLength", 128);

            SqlServerModelBuilderExtensions.UseIdentityColumns(modelBuilder);

            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.Company", b =>
                {
                    b.Property<int>("Id").ValueGeneratedOnAdd().HasColumnType("int");
                    SqlServerPropertyBuilderExtensions.UseIdentityColumn(b.Property<int>("Id"));
                    b.Property<string>("Address").HasMaxLength(500).HasColumnType("nvarchar(500)");
                    b.Property<string>("Email").HasMaxLength(200).HasColumnType("nvarchar(200)");
                    b.Property<string>("Name").IsRequired().HasMaxLength(200).HasColumnType("nvarchar(200)");
                    b.Property<string>("Phone").HasMaxLength(50).HasColumnType("nvarchar(50)");
                    b.HasKey("Id");
                    b.HasIndex("Name").IsUnique();
                    b.ToTable("Companies");
                });

            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.DetailASE", b =>
                {
                    b.Property<int>("Id").ValueGeneratedOnAdd().HasColumnType("int");
                    SqlServerPropertyBuilderExtensions.UseIdentityColumn(b.Property<int>("Id"));
                    b.Property<string>("Category").HasMaxLength(200).HasColumnType("nvarchar(200)");
                    b.Property<string>("Code").IsRequired().HasMaxLength(100).HasColumnType("nvarchar(100)");
                    b.Property<string>("Name").IsRequired().HasMaxLength(300).HasColumnType("nvarchar(300)");
                    b.HasKey("Id");
                    b.HasIndex("Code").IsUnique();
                    b.ToTable("DetailsASE");
                });

            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.Farm", b =>
                {
                    b.Property<int>("Id").ValueGeneratedOnAdd().HasColumnType("int");
                    SqlServerPropertyBuilderExtensions.UseIdentityColumn(b.Property<int>("Id"));
                    b.Property<string>("Address").HasMaxLength(500).HasColumnType("nvarchar(500)");
                    b.Property<string>("ContactPerson").HasMaxLength(200).HasColumnType("nvarchar(200)");
                    b.Property<string>("Name").IsRequired().HasMaxLength(200).HasColumnType("nvarchar(200)");
                    b.Property<string>("Phone").HasMaxLength(50).HasColumnType("nvarchar(50)");
                    b.HasKey("Id");
                    b.HasIndex("Name").IsUnique();
                    b.ToTable("Farms");
                });

            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.RIOEmployee", b =>
                {
                    b.Property<int>("Id").ValueGeneratedOnAdd().HasColumnType("int");
                    SqlServerPropertyBuilderExtensions.UseIdentityColumn(b.Property<int>("Id"));
                    b.Property<string>("FullName").IsRequired().HasMaxLength(300).HasColumnType("nvarchar(300)");
                    b.Property<string>("Phone").HasMaxLength(50).HasColumnType("nvarchar(50)");
                    b.Property<string>("Position").HasMaxLength(200).HasColumnType("nvarchar(200)");
                    b.Property<string>("TabNumber").IsRequired().HasMaxLength(50).HasColumnType("nvarchar(50)");
                    b.HasKey("Id");
                    b.HasIndex("TabNumber").IsUnique();
                    b.ToTable("RIOEmployees");
                });

            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.Request", b =>
                {
                    b.Property<int>("Id").ValueGeneratedOnAdd().HasColumnType("int");
                    SqlServerPropertyBuilderExtensions.UseIdentityColumn(b.Property<int>("Id"));
                    b.Property<string>("AttachmentPath").HasMaxLength(1000).HasColumnType("nvarchar(1000)");
                    b.Property<int>("CompanyId").HasColumnType("int");
                    b.Property<int>("DetailASEId").HasColumnType("int");
                    b.Property<DateTime?>("EliminationDate").HasColumnType("datetime2");
                    b.Property<DateTime>("FailureDate").HasColumnType("datetime2");
                    b.Property<string>("FailureDescription").IsRequired().HasMaxLength(2000).HasColumnType("nvarchar(2000)");
                    b.Property<int>("FarmId").HasColumnType("int");
                    b.Property<string>("Notes").HasMaxLength(2000).HasColumnType("nvarchar(2000)");
                    b.Property<int>("RIOEmployeeId").HasColumnType("int");
                    b.Property<int>("RegisteredById").HasColumnType("int");
                    b.Property<DateTime>("RegistrationDate").HasColumnType("datetime2");
                    b.Property<string>("RejectionReason").HasMaxLength(1000).HasColumnType("nvarchar(1000)");
                    b.Property<string>("RequestNumber").IsRequired().HasMaxLength(50).HasColumnType("nvarchar(50)");
                    b.Property<string>("Status").IsRequired().HasMaxLength(50).HasColumnType("nvarchar(50)");
                    b.HasKey("Id");
                    b.HasIndex("CompanyId");
                    b.HasIndex("DetailASEId");
                    b.HasIndex("FailureDate");
                    b.HasIndex("FarmId");
                    b.HasIndex("RegisteredById");
                    b.HasIndex("RegistrationDate");
                    b.HasIndex("RequestNumber").IsUnique();
                    b.HasIndex("RIOEmployeeId");
                    b.HasIndex("Status");
                    b.ToTable("Requests");
                });

            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.RequestHistory", b =>
                {
                    b.Property<int>("Id").ValueGeneratedOnAdd().HasColumnType("int");
                    SqlServerPropertyBuilderExtensions.UseIdentityColumn(b.Property<int>("Id"));
                    b.Property<DateTime>("ChangedAt").HasColumnType("datetime2");
                    b.Property<string>("ChangedBy").IsRequired().HasMaxLength(300).HasColumnType("nvarchar(300)");
                    b.Property<string>("Comment").HasMaxLength(1000).HasColumnType("nvarchar(1000)");
                    b.Property<string>("NewStatus").IsRequired().HasMaxLength(50).HasColumnType("nvarchar(50)");
                    b.Property<string>("OldStatus").IsRequired().HasMaxLength(50).HasColumnType("nvarchar(50)");
                    b.Property<int>("RequestId").HasColumnType("int");
                    b.HasKey("Id");
                    b.HasIndex("ChangedAt");
                    b.HasIndex("RequestId");
                    b.ToTable("RequestHistories");
                });

            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.User", b =>
                {
                    b.Property<int>("Id").ValueGeneratedOnAdd().HasColumnType("int");
                    SqlServerPropertyBuilderExtensions.UseIdentityColumn(b.Property<int>("Id"));
                    b.Property<string>("FullName").IsRequired().HasMaxLength(300).HasColumnType("nvarchar(300)");
                    b.Property<bool>("IsActive").ValueGeneratedOnAdd().HasColumnType("bit").HasDefaultValue(true);
                    b.Property<string>("Login").IsRequired().HasMaxLength(100).HasColumnType("nvarchar(100)");
                    b.Property<string>("PasswordHash").IsRequired().HasMaxLength(500).HasColumnType("nvarchar(500)");
                    b.Property<string>("Role").IsRequired().HasMaxLength(50).HasColumnType("nvarchar(50)");
                    b.HasKey("Id");
                    b.HasIndex("Login").IsUnique();
                    b.ToTable("Users");
                });

            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.Request", b =>
                {
                    b.HasOne("GomselmashWarranty.Domain.Entities.Company", "Company")
                        .WithMany("Requests")
                        .HasForeignKey("CompanyId")
                        .OnDelete(DeleteBehavior.Restrict)
                        .IsRequired();
                    b.HasOne("GomselmashWarranty.Domain.Entities.DetailASE", "DetailASE")
                        .WithMany("Requests")
                        .HasForeignKey("DetailASEId")
                        .OnDelete(DeleteBehavior.Restrict)
                        .IsRequired();
                    b.HasOne("GomselmashWarranty.Domain.Entities.Farm", "Farm")
                        .WithMany("Requests")
                        .HasForeignKey("FarmId")
                        .OnDelete(DeleteBehavior.Restrict)
                        .IsRequired();
                    b.HasOne("GomselmashWarranty.Domain.Entities.RIOEmployee", "RIOEmployee")
                        .WithMany("Requests")
                        .HasForeignKey("RIOEmployeeId")
                        .OnDelete(DeleteBehavior.Restrict)
                        .IsRequired();
                    b.HasOne("GomselmashWarranty.Domain.Entities.User", "RegisteredBy")
                        .WithMany("RegisteredRequests")
                        .HasForeignKey("RegisteredById")
                        .OnDelete(DeleteBehavior.Restrict)
                        .IsRequired();
                    b.Navigation("Company");
                    b.Navigation("DetailASE");
                    b.Navigation("Farm");
                    b.Navigation("RIOEmployee");
                    b.Navigation("RegisteredBy");
                });

            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.RequestHistory", b =>
                {
                    b.HasOne("GomselmashWarranty.Domain.Entities.Request", "Request")
                        .WithMany("History")
                        .HasForeignKey("RequestId")
                        .OnDelete(DeleteBehavior.Cascade)
                        .IsRequired();
                    b.Navigation("Request");
                });

            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.Company", b => { b.Navigation("Requests"); });
            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.DetailASE", b => { b.Navigation("Requests"); });
            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.Farm", b => { b.Navigation("Requests"); });
            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.RIOEmployee", b => { b.Navigation("Requests"); });
            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.Request", b => { b.Navigation("History"); });
            modelBuilder.Entity("GomselmashWarranty.Domain.Entities.User", b => { b.Navigation("RegisteredRequests"); });
#pragma warning restore 612, 618
        }
    }
}
