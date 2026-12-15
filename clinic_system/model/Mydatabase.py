import pymysql
# ROLE: Provides the connection to the MySQL database (XAMPP).
class Mydatabase:
    # Start with no connection; it is opened the first time connect() is called.
    def __init__(self):
        self._connection = None

    def connect(self):
        # Open a new connection only if there is none yet or the old one was closed.
        # This way all queries reuse the same connection instead of reconnecting every time.
        if self._connection is None or not self._connection.open:
            # Connection settings (XAMPP defaults): server, user, password, database, port.
            # DictCursor  -> each row comes back as a dictionary, e.g. row['patient_id'], not a tuple.
            # autocommit=False -> changes are only saved when the code calls commit();
            #                     rollback() undoes them. This is what makes a transaction all-or-nothing.
            self._connection = pymysql.connect(
                host="localhost",
                user="root",
                password="",
                database="clinic_appointments",
                port=3306,
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=False,
            )
        return self._connection

    def get_connection(self):
        return self.connect()
