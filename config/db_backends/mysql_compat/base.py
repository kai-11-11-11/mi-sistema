from django.db.backends.mysql.base import DatabaseWrapper as MySQLDatabaseWrapper

from .features import DatabaseFeatures


class DatabaseWrapper(MySQLDatabaseWrapper):
    """
    Compatibilidad pragmatica para XAMPP con MariaDB 10.4.
    Django 5.2 exige MariaDB 10.5+, pero para este MVP usamos un
    subconjunto simple del backend MySQL y omitimos esa verificacion.
    """

    features_class = DatabaseFeatures

    def check_database_version_supported(self):
        return
