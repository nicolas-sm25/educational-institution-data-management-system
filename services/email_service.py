import smtplib
from email.message import EmailMessage
from typing import List, Dict, Any


class EmailService:
    SMTP_SERVER = "smtp.gmail.com"
    SMTP_PORT = 465

    @staticmethod
    def renderizar_plantilla(texto: str, destinatario: Dict[str, Any]) -> str:
        """Reemplaza variables dinámicas como {nombre}, {codigo}, {programa}, {restante}."""
        reemplazos = {
            "{nombre}": str(destinatario.get("nombre_completo", "")),
            "{codigo}": str(destinatario.get("codigo_estudiante", "N/A")),
            "{programa}": str(destinatario.get("programa", "N/A")),
            "{restante}": f"${destinatario.get('restante', 0):,.0f}",
        }
        resultado = texto
        for clave, valor in reemplazos.items():
            resultado = resultado.replace(clave, valor)
        return resultado

    def enviar_correos_lote(
        self,
        remitente_correo: str,
        app_password: str,
        destinatarios: List[Dict[str, Any]],
        asunto: str,
        cuerpo: str,
    ) -> Dict[str, Any]:
        """
        Envía un correo personalizado por cada destinatario seleccionado.
        Cada dict en 'destinatarios' debe traer al menos: 'correo' y 'nombre_completo'.
        """
        if not remitente_correo.strip() or not app_password.strip():
            raise ValueError("Debes ingresar el correo remitente y la Contraseña de Aplicación de Google.")
        if not destinatarios:
            raise ValueError("Selecciona al menos un destinatario.")

        enviados = 0
        errores: List[str] = []

        with smtplib.SMTP_SSL(self.SMTP_SERVER, self.SMTP_PORT, timeout=15) as server:
            server.login(remitente_correo.strip(), app_password.strip())

            for dest in destinatarios:
                correo_destino = dest.get("correo", "").strip()
                if not correo_destino:
                    continue

                msg = EmailMessage()
                msg["Subject"] = self.renderizar_plantilla(asunto, dest)
                msg["From"] = remitente_correo.strip()
                msg["To"] = correo_destino
                msg.set_content(self.renderizar_plantilla(cuerpo, dest))

                try:
                    server.send_message(msg)
                    enviados += 1
                except Exception as exc:
                    errores.append(f"{dest.get('nombre_completo', correo_destino)}: {exc}")

        return {
            "enviados": enviados,
            "fallidos": len(errores),
            "detalle_errores": errores,
        }