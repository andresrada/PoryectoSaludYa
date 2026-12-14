import tempfile, os, unittest
from database import Database
from services import AuthService, AppointmentService

class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False); self.tmp.close()
        self.db = Database(self.tmp.name); self.auth = AuthService(self.db)
        self.appt = AppointmentService(self.db)
        self.auth.register('Ana','Prueba','Documento ficticio','TEST123','ClaveSegura9','ClaveSegura9')
        self.user = self.auth.login('TEST123','ClaveSegura9')

    def tearDown(self): os.unlink(self.tmp.name)

    def test_password_is_checked(self):
        self.assertIsNotNone(self.user)
        self.assertIsNone(self.auth.login('TEST123','incorrecta'))

    def test_duplicate_document_rejected(self):
        with self.assertRaises(ValueError):
            self.auth.register('Otra','Persona','Documento ficticio','TEST123','ClaveSegura9','ClaveSegura9')

    def test_create_and_block_occupied_slot(self):
        self.appt.create(self.user['id'], self.appt.SERVICES[0], self.appt.LOCATIONS[0], '2099-01-01', '08:00')
        with self.assertRaises(ValueError):
            self.appt.create(self.user['id'], self.appt.SERVICES[1], self.appt.LOCATIONS[0], '2099-01-01', '08:00')

    def test_invalid_service_rejected(self):
        with self.assertRaises(ValueError):
            self.appt.create(self.user['id'],'Servicio inventado',self.appt.LOCATIONS[0],'2099-01-01','08:00')

if __name__ == '__main__': unittest.main()
