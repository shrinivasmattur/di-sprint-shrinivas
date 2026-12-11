"""Initialize PyMySQL as MySQLdb when installed."""

try:
    import pymysql

    pymysql.install_as_MySQLdb()
except ImportError:
    # Allows running offline management commands/tests when DB_ENGINE=sqlite.
    pass
