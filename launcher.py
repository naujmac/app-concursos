import subprocess
import webbrowser
import time
import os
import sys
import atexit
import socket

def is_port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0

def main():
    base_dir = r"C:\Users\nauj\.gemini\antigravity\scratch\app-concursos"
    backend_dir = os.path.join(base_dir, "backend")
    frontend_dir = os.path.join(base_dir, "frontend")
    
    print("========================================")
    print("         APP CONCURSOS - INICIANDO      ")
    print("========================================")
    print("Por favor, NAO FECHE esta janela enquanto")
    print("estiver usando o aplicativo.")
    print("========================================\n")
    
    processes = []
    
    # Check Backend
    if is_port_in_use(8000):
        print("Backend ja esta rodando na porta 8000.")
    else:
        print("Iniciando Backend...")
        backend_process = subprocess.Popen(
            ["C:\\Users\\nauj\\AppData\\Local\\Programs\\Python\\Python312\\python.exe", "main.py"],
            cwd=backend_dir
        )
        processes.append(backend_process)
        
    # Check Frontend
    if is_port_in_use(5173):
        print("Frontend ja esta rodando na porta 5173.")
    else:
        print("Iniciando Frontend...")
        frontend_process = subprocess.Popen(
            ["C:\\Program Files\\nodejs\\npm.cmd", "run", "dev"],
            cwd=frontend_dir
        )
        processes.append(frontend_process)
    
    def cleanup():
        print("\nEncerrando servidores...")
        for p in processes:
            try:
                p.terminate()
            except:
                pass
        
    atexit.register(cleanup)
    
    # Wait a bit for servers to start
    print("Aguardando inicializacao...")
    time.sleep(4)
    
    # Open Browser
    print("Abrindo navegador...")
    webbrowser.open("http://localhost:5173")
    
    print("\n========================================")
    print("   Aplicativo em execucao no navegador! ")
    print("   FECHE ESTA JANELA PARA DESLIGAR O APP")
    print("========================================\n")
    
    # Keep running
    try:
        if processes:
            processes[0].wait()
        else:
            # If both were already running, just keep window open
            while True:
                time.sleep(1)
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
