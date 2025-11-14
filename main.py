from PIL import Image, ImageGrab
from pyzbar.pyzbar import decode
import urllib.parse
from base64 import b64decode, b32encode
import pyperclip
from otpauth_migrate_pb2 import MigrationPayload
from time import sleep


def otp(uri: str):
    # Parseia o código recebido
    query = urllib.parse.parse_qsl(uri)
    if query:
        _, data = query[0]
        data = b64decode(data)
    else:
        data = b64decode(uri)

    # Usa o protobuf pra decodificar
    payload = MigrationPayload.FromString(data)
    if not payload.otp_parameters:
        raise ValueError("Não achei Payload")

    for parameters in payload.otp_parameters:
        print(parameters)
        output = b32encode(parameters.secret).decode()
        print(output)
        pyperclip.copy(output)


def decode_qr():
    clipboard = ImageGrab.grabclipboard()
    # print(clipboard)
    imagem = None

    if isinstance(clipboard, list):
        imagem = clipboard[0]
    else:
        imagem = clipboard
    # print(imagem)

    try:
        if imagem is None:
            raise Exception("sem imagem na área de transferência")

        if isinstance(imagem, list):
            raise Exception("A área de transferência contém arquivos, não imagem.")

        decoded = decode(Image.open(imagem))

        if not imagem:
            raise Exception("Nenhum QR Code detectado.")

        retorno = [d.data.decode("utf-8", errors="ignore") for d in decoded]

        if len(retorno) == 0:
            raise Exception("Não foi possível decodificar")

        return retorno

    except Exception as e:
        print("Erro:", e)
        return


def main():
    try:
        uri = decode_qr()

        if isinstance(uri, list):
            for ur in uri:
                otp(ur)
        else:
            otp(uri)

    except Exception as e:
        print("Erro: ", e)
        sleep(5)


if __name__ == "__main__":
    main()
