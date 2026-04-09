
if __name__ == '__main__':
    import os
    from pathlib import Path

    BASE_DIR = Path(__file__).resolve().parent.parent
    DB_NAME = os.environ.get('DB_NAME', 'dev-insecure-key-change-in-production')
    DEBUG = os.environ.get('DJANGO_DEBUG', 'True').lower() == 'true'
    ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '*').split(',')

    print('DB_NAME:', DB_NAME)
    print('DEBUG:', DEBUG)