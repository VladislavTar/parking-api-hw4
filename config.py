class Config:
    SQLALCHEMY_DATABASE_URI = "sqlite:///parking.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestConfig:
    SQLALCHEMY_DATABASE_URI = "sqlite:///test_parking_4.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    TESTING = True
