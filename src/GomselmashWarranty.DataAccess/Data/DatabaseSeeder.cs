using GomselmashWarranty.Domain.Entities;
using GomselmashWarranty.Domain.Enums;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Logging;

namespace GomselmashWarranty.DataAccess.Data;

/// <summary>
/// Заполнение базы данных начальными тестовыми данными.
/// </summary>
public static class DatabaseSeeder
{
    public static async Task SeedAsync(ApplicationDbContext context, ILogger? logger = null)
    {
        try
        {
            // Применяем миграции (создаёт БД при первом запуске)
            await context.Database.MigrateAsync();

            if (await context.Users.AnyAsync())
            {
                logger?.LogInformation("База данных уже содержит данные. Сидирование пропущено.");
                return;
            }

            logger?.LogInformation("Начато заполнение базы данных тестовыми данными...");

            var users = CreateUsers();
            await context.Users.AddRangeAsync(users);
            await context.SaveChangesAsync();

            var companies = CreateCompanies();
            await context.Companies.AddRangeAsync(companies);
            await context.SaveChangesAsync();

            var farms = CreateFarms();
            await context.Farms.AddRangeAsync(farms);
            await context.SaveChangesAsync();

            var details = CreateDetails();
            await context.DetailsASE.AddRangeAsync(details);
            await context.SaveChangesAsync();

            var employees = CreateEmployees();
            await context.RIOEmployees.AddRangeAsync(employees);
            await context.SaveChangesAsync();

            var requests = CreateRequests(users, companies, farms, details, employees);
            await context.Requests.AddRangeAsync(requests);
            await context.SaveChangesAsync();

            logger?.LogInformation("Заполнение базы данных тестовыми данными завершено успешно.");
        }
        catch (Exception ex)
        {
            logger?.LogError(ex, "Ошибка при заполнении базы данных тестовыми данными.");
            throw;
        }
    }

    private static List<User> CreateUsers()
    {
        return
        [
            new User
            {
                Login = "admin",
                PasswordHash = BCrypt.Net.BCrypt.HashPassword("admin123"),
                FullName = "Иванов Иван Иванович",
                Role = UserRole.Admin,
                IsActive = true
            },
            new User
            {
                Login = "manager",
                PasswordHash = BCrypt.Net.BCrypt.HashPassword("manager123"),
                FullName = "Петрова Анна Сергеевна",
                Role = UserRole.Manager,
                IsActive = true
            },
            new User
            {
                Login = "operator",
                PasswordHash = BCrypt.Net.BCrypt.HashPassword("operator123"),
                FullName = "Сидоров Алексей Николаевич",
                Role = UserRole.Operator,
                IsActive = true
            }
        ];
    }

    private static List<Company> CreateCompanies()
    {
        return
        [
            new Company { Name = "ООО \"АгроТехСервис\"", Address = "г. Минск, ул. Промышленная, 15", Phone = "+375 (17) 345-67-89", Email = "info@agrotech.by" },
            new Company { Name = "ЗАО \"БелАгроМаш\"", Address = "г. Гомель, пр-т Ленина, 42", Phone = "+375 (232) 55-44-33", Email = "sales@belagromash.by" },
            new Company { Name = "ООО \"МехСервисПлюс\"", Address = "г. Брест, ул. Машиностроителей, 8", Phone = "+375 (162) 40-20-10", Email = "service@mechplus.by" },
            new Company { Name = "ЧП \"ТехноАгро\"", Address = "г. Могилёв, ул. Челюскинцев, 21", Phone = "+375 (222) 31-12-13", Email = "contact@technoagro.by" },
            new Company { Name = "ООО \"ФермерМаш\"", Address = "г. Витебск, ул. Гагарина, 5", Phone = "+375 (212) 66-77-88", Email = "office@fermermash.by" }
        ];
    }

    private static List<Farm> CreateFarms()
    {
        return
        [
            new Farm { Name = "СПК \"Заря\"", Address = "Гомельская обл., Добрушский р-н, аг. Заря", ContactPerson = "Ковалёв Пётр Андреевич", Phone = "+375 (29) 611-22-33" },
            new Farm { Name = "ОАО \"Нива\"", Address = "Минская обл., Слуцкий р-н, г. Слуцк", ContactPerson = "Новикова Елена Викторовна", Phone = "+375 (29) 722-33-44" },
            new Farm { Name = "КСУП \"Прогресс\"", Address = "Брестская обл., Кобринский р-н, д. Прогресс", ContactPerson = "Морозов Дмитрий Игоревич", Phone = "+375 (33) 633-44-55" },
            new Farm { Name = "СПК \"Рассвет\"", Address = "Гродненская обл., Лидский р-н, аг. Рассвет", ContactPerson = "Волкова Татьяна Михайловна", Phone = "+375 (44) 744-55-66" },
            new Farm { Name = "ОАО \"Полесье\"", Address = "Гомельская обл., Мозырский р-н, г. Мозырь", ContactPerson = "Жуков Сергей Павлович", Phone = "+375 (25) 855-66-77" }
        ];
    }

    private static List<DetailASE> CreateDetails()
    {
        return
        [
            new DetailASE { Code = "ASE-001", Name = "Жатка зерновая 6м", Category = "Жатки" },
            new DetailASE { Code = "ASE-002", Name = "Молотильный барабан", Category = "Молотильный аппарат" },
            new DetailASE { Code = "ASE-003", Name = "Соломотряс", Category = "Соломотряс" },
            new DetailASE { Code = "ASE-004", Name = "Вентилятор очистки", Category = "Система очистки" },
            new DetailASE { Code = "ASE-005", Name = "Бункер зерновой", Category = "Бункер" },
            new DetailASE { Code = "ASE-006", Name = "Гидронасос основной", Category = "Гидравлика" },
            new DetailASE { Code = "ASE-007", Name = "Ремень приводной 2HB-3200", Category = "Трансмиссия" },
            new DetailASE { Code = "ASE-008", Name = "Датчик влажности зерна", Category = "Электроника" },
            new DetailASE { Code = "ASE-009", Name = "Редуктор привода жатки", Category = "Трансмиссия" },
            new DetailASE { Code = "ASE-010", Name = "Шнек выгрузной", Category = "Выгрузное устройство" }
        ];
    }

    private static List<RIOEmployee> CreateEmployees()
    {
        return
        [
            new RIOEmployee { TabNumber = "RIO-001", FullName = "Кузнецов Андрей Владимирович", Position = "Ведущий инженер", Phone = "+375 (29) 101-11-11" },
            new RIOEmployee { TabNumber = "RIO-002", FullName = "Мельникова Ольга Петровна", Position = "Инженер по гарантии", Phone = "+375 (29) 202-22-22" },
            new RIOEmployee { TabNumber = "RIO-003", FullName = "Громов Сергей Александрович", Position = "Старший техник", Phone = "+375 (33) 303-33-33" },
            new RIOEmployee { TabNumber = "RIO-004", FullName = "Лебедева Ирина Васильевна", Position = "Специалист по рекламациям", Phone = "+375 (44) 404-44-44" },
            new RIOEmployee { TabNumber = "RIO-005", FullName = "Романов Виктор Дмитриевич", Position = "Инженер-механик", Phone = "+375 (25) 505-55-55" }
        ];
    }

    private static List<Request> CreateRequests(
        List<User> users, List<Company> companies, List<Farm> farms,
        List<DetailASE> details, List<RIOEmployee> employees)
    {
        var admin = users[0];
        var manager = users[1];
        var operatorUser = users[2];

        var requests = new List<Request>
        {
            CreateRequest("ЗАЯ-2026-0001", new DateTime(2026, 1, 10), new DateTime(2026, 1, 11),
                farms[0], companies[0], details[0], employees[0], admin,
                "Трещина в раме жатки зерновой при работе на повышенных оборотах.",
                new DateTime(2026, 1, 20), RequestStatus.Completed, null, null,
                [History(admin.FullName, new DateTime(2026, 1, 11, 9, 0, 0), RequestStatus.New, RequestStatus.InWork, "Заявка принята в работу."),
                 History(admin.FullName, new DateTime(2026, 1, 15, 14, 30, 0), RequestStatus.InWork, RequestStatus.Approved, "Дефект подтверждён, одобрена замена."),
                 History(employees[0].FullName, new DateTime(2026, 1, 20, 16, 0, 0), RequestStatus.Approved, RequestStatus.Completed, "Рама заменена, испытания пройдены.")]),

            CreateRequest("ЗАЯ-2026-0002", new DateTime(2026, 1, 15), new DateTime(2026, 1, 15),
                farms[1], companies[1], details[1], employees[1], manager,
                "Повышенная вибрация молотильного барабана, подозрение на дисбаланс.",
                null, RequestStatus.InWork, null, null,
                [History(manager.FullName, new DateTime(2026, 1, 15, 10, 15, 0), RequestStatus.New, RequestStatus.InWork, "Назначен выезд специалиста.")]),

            CreateRequest("ЗАЯ-2026-0003", new DateTime(2026, 2, 1), new DateTime(2026, 2, 2),
                farms[2], companies[2], details[2], employees[2], operatorUser,
                "Деформация клавиш соломотряса после попадания постороннего предмета.",
                null, RequestStatus.New, null, null,
                []),

            CreateRequest("ЗАЯ-2026-0004", new DateTime(2026, 2, 5), new DateTime(2026, 2, 6),
                farms[3], companies[3], details[3], employees[3], admin,
                "Снижение эффективности очистки зерна, износ лопаток вентилятора.",
                new DateTime(2026, 2, 18), RequestStatus.Completed, null, null,
                [History(admin.FullName, new DateTime(2026, 2, 6, 11, 0, 0), RequestStatus.New, RequestStatus.InWork, "Принята в работу."),
                 History(manager.FullName, new DateTime(2026, 2, 10, 9, 30, 0), RequestStatus.InWork, RequestStatus.Approved, "Одобрена замена вентилятора."),
                 History(employees[3].FullName, new DateTime(2026, 2, 18, 15, 0, 0), RequestStatus.Approved, RequestStatus.Completed, "Вентилятор заменён.")]),

            CreateRequest("ЗАЯ-2026-0005", new DateTime(2026, 2, 12), new DateTime(2026, 2, 12),
                farms[4], companies[4], details[4], employees[4], manager,
                "Протечка в сварном шве бункера зернового.",
                null, RequestStatus.Approved, null, "Требуется срочная замена.",
                [History(manager.FullName, new DateTime(2026, 2, 12, 13, 0, 0), RequestStatus.New, RequestStatus.InWork, "Осмотр на месте."),
                 History(admin.FullName, new DateTime(2026, 2, 14, 10, 0, 0), RequestStatus.InWork, RequestStatus.Approved, "Гарантийный случай подтверждён.")]),

            CreateRequest("ЗАЯ-2026-0006", new DateTime(2026, 3, 1), new DateTime(2026, 3, 2),
                farms[0], companies[1], details[5], employees[0], operatorUser,
                "Падение давления в гидросистеме, предположительно неисправность гидронасоса.",
                null, RequestStatus.Rejected, "Повреждение вызвано использованием несертифицированного масла.", null,
                [History(operatorUser.FullName, new DateTime(2026, 3, 2, 8, 30, 0), RequestStatus.New, RequestStatus.InWork, "Передано на экспертизу."),
                 History(admin.FullName, new DateTime(2026, 3, 5, 16, 0, 0), RequestStatus.InWork, RequestStatus.Rejected, "Экспертиза выявила нарушение условий эксплуатации.")]),

            CreateRequest("ЗАЯ-2026-0007", new DateTime(2026, 3, 10), new DateTime(2026, 3, 11),
                farms[1], companies[2], details[6], employees[1], manager,
                "Обрыв приводного ремня 2HB-3200 при штатной нагрузке.",
                new DateTime(2026, 3, 19), RequestStatus.Completed, null, null,
                [History(manager.FullName, new DateTime(2026, 3, 11, 9, 0, 0), RequestStatus.New, RequestStatus.InWork, "Заявка зарегистрирована."),
                 History(manager.FullName, new DateTime(2026, 3, 13, 12, 0, 0), RequestStatus.InWork, RequestStatus.Approved, "Дефект производственный."),
                 History(employees[1].FullName, new DateTime(2026, 3, 19, 17, 0, 0), RequestStatus.Approved, RequestStatus.Completed, "Ремень заменён по гарантии.")]),

            CreateRequest("ЗАЯ-2026-0008", new DateTime(2026, 4, 2), new DateTime(2026, 4, 3),
                farms[2], companies[3], details[7], employees[2], admin,
                "Датчик влажности зерна показывает некорректные значения.",
                null, RequestStatus.InWork, null, null,
                [History(admin.FullName, new DateTime(2026, 4, 3, 10, 0, 0), RequestStatus.New, RequestStatus.InWork, "Направлен запрос в сервисный центр.")]),

            CreateRequest("ЗАЯ-2026-0009", new DateTime(2026, 4, 15), new DateTime(2026, 4, 15),
                farms[3], companies[4], details[8], employees[3], operatorUser,
                "Повышенный шум и нагрев редуктора привода жатки.",
                null, RequestStatus.New, null, "Жатка остановлена до выяснения причины.",
                []),

            CreateRequest("ЗАЯ-2026-0010", new DateTime(2026, 5, 5), new DateTime(2026, 5, 6),
                farms[4], companies[0], details[9], employees[4], manager,
                "Износ витков шнека выгрузного раньше нормативного срока.",
                new DateTime(2026, 5, 20), RequestStatus.Completed, null, null,
                [History(manager.FullName, new DateTime(2026, 5, 6, 9, 45, 0), RequestStatus.New, RequestStatus.InWork, "Проведена диагностика."),
                 History(admin.FullName, new DateTime(2026, 5, 10, 11, 0, 0), RequestStatus.InWork, RequestStatus.Approved, "Признан гарантийным случаем."),
                 History(employees[4].FullName, new DateTime(2026, 5, 20, 14, 30, 0), RequestStatus.Approved, RequestStatus.Completed, "Шнек заменён.")]),

            CreateRequest("ЗАЯ-2026-0011", new DateTime(2026, 6, 1), new DateTime(2026, 6, 1),
                farms[0], companies[2], details[0], employees[0], admin,
                "Повреждение режущего аппарата жатки вследствие столкновения с камнем.",
                null, RequestStatus.Rejected, "Механическое повреждение не является гарантийным случаем.", null,
                [History(admin.FullName, new DateTime(2026, 6, 1, 15, 0, 0), RequestStatus.New, RequestStatus.InWork, "Запрошены фото повреждений."),
                 History(admin.FullName, new DateTime(2026, 6, 3, 10, 0, 0), RequestStatus.InWork, RequestStatus.Rejected, "Отказано по результатам экспертизы.")]),

            CreateRequest("ЗАЯ-2026-0012", new DateTime(2026, 7, 10), new DateTime(2026, 7, 11),
                farms[1], companies[3], details[3], employees[1], operatorUser,
                "Разрушение подшипникового узла вентилятора очистки.",
                null, RequestStatus.Approved, null, null,
                [History(operatorUser.FullName, new DateTime(2026, 7, 11, 8, 0, 0), RequestStatus.New, RequestStatus.InWork, "Ожидается поставка запчастей."),
                 History(manager.FullName, new DateTime(2026, 7, 14, 13, 30, 0), RequestStatus.InWork, RequestStatus.Approved, "Согласована гарантийная замена.")]),

            CreateRequest("ЗАЯ-2026-0013", new DateTime(2026, 8, 3), new DateTime(2026, 8, 4),
                farms[2], companies[4], details[5], employees[2], manager,
                "Утечка рабочей жидкости через корпус гидронасоса.",
                null, RequestStatus.InWork, null, null,
                [History(manager.FullName, new DateTime(2026, 8, 4, 11, 20, 0), RequestStatus.New, RequestStatus.InWork, "Ведётся диагностика.")]),

            CreateRequest("ЗАЯ-2026-0014", new DateTime(2026, 9, 12), new DateTime(2026, 9, 12),
                farms[3], companies[0], details[1], employees[3], admin,
                "Трещина на корпусе молотильного барабана в зоне сварного шва.",
                new DateTime(2026, 9, 25), RequestStatus.Completed, null, null,
                [History(admin.FullName, new DateTime(2026, 9, 12, 14, 0, 0), RequestStatus.New, RequestStatus.InWork, "Создана заявка."),
                 History(admin.FullName, new DateTime(2026, 9, 16, 9, 0, 0), RequestStatus.InWork, RequestStatus.Approved, "Одобрено."),
                 History(employees[3].FullName, new DateTime(2026, 9, 25, 16, 30, 0), RequestStatus.Approved, RequestStatus.Completed, "Барабан заменён.")]),

            CreateRequest("ЗАЯ-2026-0015", new DateTime(2026, 10, 1), new DateTime(2026, 10, 2),
                farms[4], companies[1], details[7], employees[4], operatorUser,
                "Отсутствие сигнала от датчика влажности зерна после обновления прошивки.",
                null, RequestStatus.New, null, "Проверить совместимость прошивки.",
                [])
        };

        return requests;
    }

    private static Request CreateRequest(
        string number, DateTime failureDate, DateTime registrationDate,
        Farm farm, Company company, DetailASE detail, RIOEmployee employee, User registeredBy,
        string description, DateTime? eliminationDate, RequestStatus status,
        string? rejectionReason, string? notes,
        List<RequestHistory> history)
    {
        var request = new Request
        {
            RequestNumber = number,
            FailureDate = failureDate,
            RegistrationDate = registrationDate,
            Farm = farm,
            Company = company,
            DetailASE = detail,
            RIOEmployee = employee,
            RegisteredBy = registeredBy,
            FailureDescription = description,
            EliminationDate = eliminationDate,
            Status = status,
            RejectionReason = rejectionReason,
            Notes = notes
        };

        foreach (var h in history)
        {
            h.Request = request;
            request.History.Add(h);
        }

        return request;
    }

    private static RequestHistory History(string changedBy, DateTime changedAt,
        RequestStatus oldStatus, RequestStatus newStatus, string? comment)
    {
        return new RequestHistory
        {
            ChangedBy = changedBy,
            ChangedAt = changedAt,
            OldStatus = oldStatus,
            NewStatus = newStatus,
            Comment = comment
        };
    }
}
