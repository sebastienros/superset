# Aspire Python AppHost for Apache Superset local development
# Run with: aspire start

import os

from aspire_app import ReferenceExpression, create_builder


APPHOST_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(APPHOST_DIR)
DATABASE_PORT = 15432


with create_builder() as builder:
    database_host = builder.add_parameter_with_value(
        "superset-database-host",
        "host.docker.internal",
    )
    database_user = builder.add_parameter_with_value(
        "superset-database-user",
        "superset",
    )

    admin_password = builder.add_parameter_with_generated_value(
        "superset-admin-password",
        {
            "MinLength": 20,
            "Lower": True,
            "Upper": True,
            "Numeric": True,
            "Special": False,
            "MinUpper": 2,
            "MinNumeric": 2,
        },
        secret=True,
        persist=True,
    )
    database_password = builder.add_parameter_with_generated_value(
        "superset-postgres-password",
        {
            "MinLength": 24,
            "Lower": True,
            "Upper": True,
            "Numeric": True,
            "Special": False,
            "MinUpper": 2,
            "MinNumeric": 2,
        },
        secret=True,
        persist=True,
    )
    superset_secret_key = builder.add_parameter_with_generated_value(
        "superset-secret-key",
        {
            "MinLength": 42,
            "Lower": True,
            "Upper": True,
            "Numeric": True,
            "Special": False,
            "MinUpper": 2,
            "MinNumeric": 2,
        },
        secret=True,
        persist=True,
    )

    postgres = builder.add_postgres("superset-db")
    postgres.with_user_name(database_user)
    postgres.with_password(database_password)
    postgres.with_host_port(port=DATABASE_PORT)
    postgres.with_data_volume(name="superset-db-data")

    superset_database = postgres.add_database("superset")
    superset_database.with_connection_property(
        "Host",
        ReferenceExpression.format_string("{0}", database_host),
    )
    superset_database.with_connection_property("Port", str(DATABASE_PORT))

    superset_compose = builder.add_executable(
        "superset-compose",
        os.path.join(APPHOST_DIR, "aspire-compose-light.sh"),
        REPO_ROOT,
        [],
    )
    superset_compose.wait_for(postgres)
    superset_compose.with_environment("ADMIN_PASSWORD", admin_password)
    superset_compose.with_environment("DATABASE_DIALECT", "postgresql+psycopg2")
    superset_compose.with_environment("DATABASE_USER", database_user)
    superset_compose.with_environment("DATABASE_PASSWORD", database_password)
    superset_compose.with_environment("DATABASE_HOST", database_host)
    superset_compose.with_environment("DATABASE_PORT", str(DATABASE_PORT))
    superset_compose.with_environment("DATABASE_DB", "superset")
    superset_compose.with_environment("EXAMPLES_USER", database_user)
    superset_compose.with_environment("EXAMPLES_PASSWORD", database_password)
    superset_compose.with_environment("EXAMPLES_HOST", database_host)
    superset_compose.with_environment("EXAMPLES_PORT", str(DATABASE_PORT))
    superset_compose.with_environment("EXAMPLES_DB", "superset")
    superset_compose.with_environment("SUPERSET__SQLALCHEMY_DATABASE_URI", superset_database)
    superset_compose.with_environment("SUPERSET__SQLALCHEMY_EXAMPLES_URI", superset_database)
    superset_compose.with_environment("SUPERSET_SECRET_KEY", superset_secret_key)
    superset_compose.with_http_endpoint(
        name="backend",
        port=8088,
        target_port=8088,
        is_proxied=False,
    )
    superset_compose.with_http_health_check(
        endpoint_name="backend",
        path="/health",
    )
    superset_compose.with_reference(postgres, connection_name="superset-db")

    builder.run()
