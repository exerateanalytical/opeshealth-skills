package org.opes.ohn.probe;

import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;
import org.springframework.jdbc.datasource.DriverManagerDataSource;

/** Each module uses its own schema on the temporary server started by the replay. */
public class DurableFixture {
    public static DriverManagerDataSource migrate(String module) throws Exception {
        var base = "jdbc:postgresql://127.0.0.1:" + Integer.parseInt(System.getenv("OPES_PROBE_PORT")) + "/postgres";
        var password = Objects.requireNonNull(System.getenv("OPES_PROBE_PASSWORD"));
        var schema = "probe_" + UUID.randomUUID().toString().replace("-", "");
        var admin = new DriverManagerDataSource(base, "workflow_probe", password);
        try (var c=admin.getConnection(); var s=c.createStatement()) { s.execute("CREATE SCHEMA " + schema); }
        var ds = new DriverManagerDataSource(base + "?currentSchema=" + schema,"workflow_probe",password);
        var src = Path.of(System.getenv("OHN_PROBE_SOURCE"), "server");
        var dir = src.resolve("modules/ohn-" + module + "/src/main/resources/db/migration/ohn" + module);
        try (var c=ds.getConnection(); var s=c.createStatement(); Stream<Path> files=Files.list(dir)) {
            s.execute(Files.readString(src.resolve("platform-lib/src/main/resources/db/platform/V1__platform_tables.sql")));
            var migrations = files.filter(p->p.getFileName().toString().matches("V[0-9]+__.*[.]sql"))
                    .sorted(Comparator.comparingInt(p -> Integer.parseInt(p.getFileName().toString().split("__")[0].substring(1)))).toList();
            if (migrations.isEmpty()) throw new IllegalStateException("Missing migration files");
            for (var path : migrations) s.execute(Files.readString(path));
        }
        return ds;
    }
}
