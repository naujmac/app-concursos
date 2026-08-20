import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin

BASE_URL = "https://www.pciconcursos.com.br"

def get_open_concursos():
    """Busca concursos abertos na pgina principal ou por regio"""
    # Para simplificar, vamos pegar os nacionais e de algumas regies
    url = f"{BASE_URL}/concursos/"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        return []

    soup = BeautifulSoup(response.content, 'lxml')
    concursos = []

    # O site pci concursos lista os concursos dentro de divs com class "ca"
    for div in soup.select('div.ca'):
        title_a = div.select_one('a')
        if not title_a:
            continue
        
        title = title_a.text.strip()
        link = title_a['href']
        
        # O nmero de vagas e nvel de escolaridade
        vagas = div.select_one('div.vagas')
        vagas_text = vagas.text.strip() if vagas else ""
        
        # Salrio
        salario = div.select_one('div.salario')
        salario_text = salario.text.strip() if salario else ""

        concursos.append({
            'title': title,
            'link': link,
            'vagas': vagas_text,
            'salario': salario_text
        })
        
    return concursos

def get_concurso_details(url):
    """Extrai os links dos PDFs (Edital e Provas) da pgina de um concurso"""
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        return {"editais": [], "provas": []}

    soup = BeautifulSoup(response.content, 'lxml')
    
    editais = []
    provas = []

    # Pci concursos geralmente coloca editais em links com target="_blank" e texto "Edital"
    # Provas podem estar em outra seo, mas vamos procurar links que paream PDFs ou que contenham a palavra Edital/Prova
    for a in soup.find_all('a', href=True):
        text = a.text.strip().lower()
        href = a['href']
        
        # Completar URL relativa
        if href.startswith('/'):
            href = urljoin(BASE_URL, href)
            
        if 'edital' in text:
            editais.append({'title': a.text.strip(), 'link': href})
        elif 'prova' in text or 'gabarito' in text:
            provas.append({'title': a.text.strip(), 'link': href})

    return {
        "editais": editais,
        "provas": provas
    }

def get_provas_anteriores(query):
    """Busca provas anteriores (PCI concursos tem uma seo /provas/)"""
    # Converter a query para minsculas e substituir espaos por hfen se necessrio, 
    # ou apenas enviar na URL. O PCI Concursos aceita o termo logo aps a barra para buscas simples.
    formatted_query = query.lower().replace(" ", "-")
    url = f"{BASE_URL}/provas/{formatted_query}"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    
    try:
        response = requests.get(url, headers=headers)
    except Exception:
        return []
        
    if response.status_code != 200:
        return []
        
    soup = BeautifulSoup(response.content, 'lxml')
    resultados = []
    
    # O site PCI Concursos lista as provas em uma tabela com id "lista_provas"
    tabela = soup.find('table', id='lista_provas')
    if not tabela:
        return []
        
    for tr in tabela.find('tbody').find_all('tr'):
        # A primeira clula tem o link da prova
        td = tr.find('td')
        if td:
            a = td.find('a')
            if a:
                title = a.text.strip()
                link = a['href']
                
                # Alguns links podem ser relativos
                if link.startswith('/'):
                    link = urljoin(BASE_URL, link)
                    
                resultados.append({'title': title, 'link': link})
                
    return resultados
