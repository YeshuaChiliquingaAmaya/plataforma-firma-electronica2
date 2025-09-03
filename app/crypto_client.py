import os
import PyKCS11

# Ruta a la librería compartida de SoftHSMv2.
# Esta ruta es DENTRO del contenedor de la aplicación,
# y gracias a nuestro Dockerfile, la librería está disponible.
SOFTHSM_LIB = '/usr/lib/softhsm/libsofthsm2.so'

# Leemos el PIN de usuario desde las variables de entorno
USER_PIN = os.getenv("USER_PIN")

def sign_hash(data_hash: bytes) -> bytes:
    """
    Firma un hash de datos utilizando la clave privada en el SoftHSM.

    Args:
        data_hash: El hash (por ejemplo, SHA-256) de los datos a firmar.

    Returns:
        La firma digital en formato de bytes.
    """
    # Cargar la librería PKCS#11
    pkcs11 = PyKCS11.PyKCS11Lib()
    pkcs11.load(SOFTHSM_LIB)

    # Obtener la primera ranura (slot) con un token presente
    slot = pkcs11.getSlotList(tokenPresent=True)[0]

    # Abrir una sesión con el token en modo Lectura/Escritura
    session = pkcs11.openSession(slot, PyKCS11.CKF_SERIAL_SESSION | PyKCS11.CKF_RW_SESSION)
    
    try:
        # Iniciar sesión en el token con el PIN de usuario
        session.login(pin=USER_PIN)

        # Buscar la clave de firma privada.
        # Por ahora, asumimos que es la única clave privada en el token.
        # En un sistema real, la buscaríamos por una etiqueta (label) específica.
        # Buscamos la clave privada por su etiqueta (label) para ser más específicos.
        private_key = session.findObjects(
            [(PyKCS11.CKA_CLASS, PyKCS11.CKO_PRIVATE_KEY),
             (PyKCS11.CKA_LABEL, 'signing-key')]
        )[0]

        # Definir el mecanismo de firma (RSA con SHA-256)
        mechanism = PyKCS11.Mechanism(PyKCS11.CKM_SHA256_RSA_PKCS, None)
        
        # Realizar la operación de firma
        signature = bytes(session.sign(private_key, data_hash, mechanism))
        
        return signature
    finally:
        # Asegurarnos de que siempre cerramos la sesión y el login
        session.logout()
        session.closeSession()