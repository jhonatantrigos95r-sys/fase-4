import sys
from modelos.entidad_base import Cliente
from servicios.servicios import ReservaSala, AlquilerEquipo, AsesoriaProfesional
from servicios.reserva import Reserva
from utils.logger import Logger
from utils.excepciones import ErrorSistemaFJ

def mostrar_menu():
    print("\n" + "="*30)
    print("  SOFTWARE FJ - GESTIÓN")
    print("="*30)
    print("1. Registrar Nuevo Cliente")
    print("2. Ver Catálogo de Servicios")
    print("3. Crear y Confirmar Reserva")
    print("4. Ver Logs del Sistema")
    print("5. Salir")
    return input("Seleccione una opción: ")

def ejecutar_sistema():
    # Datos simulados para no empezar desde cero
    clientes = {}
    servicios = {
        "S01": ReservaSala("S01", "Sala Creativa", 45000, 8, "Piso 2"),
        "E01": AlquilerEquipo("E01", "Laptop HP", 60000, "Tecnología", 10),
        "A01": AsesoriaProfesional("A01", "Consultoría TI", 100000, "Ing. Gomez", "Sistemas")
    }
    reservas = []

    Logger.separador("SESIÓN INICIADA POR USUARIO")

    while True:
        opcion = mostrar_menu()

        try:
            if opcion == "1":
                print("\n--- Registro de Cliente ---")
                nom = input("Nombre completo: ")
                ide = input("Identificación (5-15 alfanumérico): ")
                cor = input("Correo: ")
                tel = input("Teléfono (opcional): ")
                
                nuevo_cliente = Cliente(nom, ide, cor, tel)
                clientes[ide] = nuevo_cliente
                print(f"✅ Cliente {nom} registrado con éxito.")
                Logger.info(f"Cliente creado vía consola: {ide}")

            elif opcion == "2":
                print("\n--- Catálogo de Servicios Disponibles ---")
                for s in servicios.values():
                    print(s.describir())

            elif opcion == "3":
                if not clientes:
                    print("❌ Error: Debe registrar al menos un cliente primero.")
                    continue
                
                print("\n--- Crear Reserva ---")
                id_cli = input("ID del cliente: ")
                if id_cli not in clientes:
                    print("❌ Cliente no encontrado.")
                    continue
                
                print("Servicios disponibles:", list(servicios.keys()))
                id_ser = input("Código del servicio: ")
                if id_ser not in servicios:
                    print("❌ Servicio no encontrado.")
                    continue
                
                horas = float(input("Duración (en horas/días según servicio): "))
                
                # Proceso de Reserva con manejo de excepciones
                res = Reserva(clientes[id_cli], servicios[id_ser], horas)
                
                print("¿Desea aplicar impuesto? (ej: 0.19 para 19%, 0 para ninguno)")
                imp = float(input("Impuesto: "))
                
                if res.confirmar(impuesto=imp):
                    reservas.append(res)
                    print(f"✅ Reserva confirmada. Costo total: ${res.costo_total:,.2f}")

            elif opcion == "4":
                print("\n--- Últimos eventos en Log ---")
                try:
                    with open("sistema_fj.log", "r") as f:
                        print(f.readlines()[-10:]) # Muestra las últimas 10 líneas
                except FileNotFoundError:
                    print("El archivo de log aún no se ha generado.")

            elif opcion == "5":
                print("Saliendo del sistema...")
                Logger.info("Sesión cerrada por el usuario.")
                break
            
            else:
                print("Opción no válida.")

        except ErrorSistemaFJ as e:
            # Aquí capturamos todas tus excepciones personalizadas
            print(f"\n ERROR DE NEGOCIO: {e.mensaje}")
            Logger.warning(f"Error controlado: {e.mensaje}")
            
        except ValueError:
            print("\n ERROR: Por favor ingrese valores numéricos donde corresponda.")
            
        except Exception as e:
            print(f"\n ERROR CRÍTICO: {e}")
            Logger.error("Excepción no controlada en el menú", e)

if __name__ == "__main__":
    ejecutar_sistema()