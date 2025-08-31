#!/usr/bin/env python3
"""
Script simplificado para gerar executável
Versão mais conservadora mas mais confiável
"""

import os
import sys
from pathlib import Path

def install_all_requirements():
    """Instalar todas as dependências necessárias"""
    print("Instalando todas as dependências...")
    requirements = [
        "pyinstaller",
        "pandas", 
        "numpy",
        "openpyxl"
    ]
    
    for req in requirements:
        print(f"Instalando {req}...")
        os.system(f"pip install {req}")
    
    print("✓ Todas as dependências instaladas")

def build_simple():
    """Build direto sem .spec complexo"""
    print("Construindo executável (método simples)...")
    
    # Comando mais simples e confiável
    cmd = (
        "pyinstaller "
        "--onefile "
        "--noconsole "
        "--name Sistema_Acompanhamento_Alunos "
        "main.py"
    )
    
    print(f"Executando: {cmd}")
    result = os.system(cmd)
    
    if result == 0:
        exe_path = Path("dist/Sistema_Acompanhamento_Alunos.exe")
        if exe_path.exists():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(f"✓ Executável criado: {exe_path}")
            print(f"✓ Tamanho: {size_mb:.1f} MB")
            return True
        else:
            print("✗ Executável não encontrado")
            return False
    else:
        print("✗ Erro na compilação")
        return False

def cleanup_simple():
    """Limpeza básica"""
    print("Limpando...")
    import shutil
    
    if os.path.exists('build'):
        shutil.rmtree('build')
        print("✓ Pasta build removida")
    
    # Remover .spec se foi criado automaticamente
    if os.path.exists('Sistema_Acompanhamento_Alunos.spec'):
        os.remove('Sistema_Acompanhamento_Alunos.spec')
        print("✓ Arquivo .spec temporário removido")

def main():
    """Build simples e confiável"""
    print("="*50)
    print("BUILD SIMPLES - SISTEMA DE ALUNOS")
    print("="*50)
    
    if not os.path.exists('main.py'):
        print("✗ Erro: main.py não encontrado!")
        return
    
    try:
        install_all_requirements()
        
        if build_simple():
            cleanup_simple()
            print("\n" + "="*50)
            print("✓ BUILD CONCLUÍDO!")
            print("✓ Executável: dist/Sistema_Acompanhamento_Alunos.exe")
            print("\nTeste o executável:")
            print("cd dist")
            print("Sistema_Acompanhamento_Alunos.exe")
            print("="*50)
        else:
            print("✗ Build falhou! Verifique os erros acima.")
            
    except Exception as e:
        print(f"✗ Erro: {e}")

if __name__ == "__main__":
    main()