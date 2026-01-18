# engine.py
import requests
import re
import socket
import whois
import json
import concurrent.futures
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
from functools import lru_cache


def obter_conteudo(url):
    """Obtém conteúdo HTML com timeout reduzido"""
    try:
        resposta = requests.get(
            url, 
            timeout=10,  # Aumentado para permitir mais tempo para carregamento
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"
            }
        )
        resposta.raise_for_status()
        return resposta.text
    except requests.exceptions.Timeout:
        print(f"Timeout ao acessar {url}")
        return ""
    except requests.exceptions.RequestException as e:
        print(f"Erro ao acessar {url}: {e}")
        return ""


def extrair_conteudo_javascript(html):
    """Extrai conteúdo de scripts JavaScript"""
    if not html:
        return ""
    try:
        scripts = re.findall(r"<script[^>]*>(.*?)</script>", html, re.DOTALL | re.IGNORECASE)
        return " ".join(script.strip() for script in scripts if script.strip())
    except:
        return ""


def extrair_json_embutido(html):
    """Extrai JSON embutido em scripts"""
    if not html:
        return ""
    try:
        soup = BeautifulSoup(html, 'html.parser')
        scripts = soup.find_all('script', type='application/json')
        dados = []
        for script in scripts:
            if script.string and script.string.strip():
                dados.append(script.string.strip())
        return " ".join(dados)
    except:
        return ""


def obter_conteudo_completo(url):
    """Obtém conteúdo completo da página"""
    html = obter_conteudo(url)
    if not html:
        return ""
    
    js = extrair_conteudo_javascript(html)
    json_data = extrair_json_embutido(html)
    
    return f"{html}\n{js}\n{json_data}"


def extrair_emails(conteudo):
    """Extrai emails do conteúdo"""
    if not conteudo:
        return []
    try:
        padrao = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(padrao, conteudo, re.IGNORECASE)
        return list(set(emails))[:50]
    except:
        return []


def extrair_telefones(conteudo):
    """Extrai telefones usando a fórmula exata fornecida pelo usuário"""
    if not conteudo:
        return []
    
    try:
        # Lista completa de indicativos fornecida pelo usuário
        indicativos = [
            "21", "91", "92", "96", "93",
            "+1", "+7", "+20", "+27", "+30", "+31", "+32", "+33", "+34", "+36", "+39", "+40", "+41", "+43", "+44", "+45", "+46", "+47", "+48", "+49",
            "+51", "+52", "+53", "+54", "+55", "+56", "+57", "+58", "+60", "+61", "+62", "+63", "+64", "+65", "+66", "+81", "+82", "+84", "+86", "+90",
            "+91", "+92", "+93", "+94", "+95", "+98", "+211", "+212", "+213", "+216", "+218", "+220", "+221", "+222", "+223", "+224", "+225", "+226",
            "+227", "+228", "+229", "+230", "+231", "+232", "+233", "+234", "+235", "+236", "+237", "+238", "+239", "+240", "+241", "+242", "+243",
            "+244", "+245", "+246", "+247", "+248", "+249", "+250", "+251", "+252", "+253", "+254", "+255", "+256", "+257", "+258", "+260", "+261",
            "+262", "+263", "+264", "+265", "+266", "+267", "+268", "+269", "+290", "+291", "+297", "+298", "+299", "+350", "+351", "+352", "+353",
            "+354", "+355", "+356", "+357", "+358", "+359", "+370", "+371", "+372", "+373", "+374", "+375", "+376", "+377", "+378", "+379", "+380",
            "+381", "+382", "+383", "+385", "+386", "+387", "+389", "+420", "+421", "+423", "+500", "+501", "+502", "+503", "+504", "+505", "+506",
            "+507", "+508", "+509", "+590", "+591", "+592", "+593", "+594", "+595", "+596", "+597", "+598", "+599", "+670", "+672", "+673", "+674",
            "+675", "+676", "+677", "+678", "+679", "+680", "+681", "+682", "+683", "+685", "+686", "+687", "+688", "+689", "+690", "+691", "+692",
            "+850", "+852", "+853", "+855", "+856", "+872", "+880", "+886", "+960", "+961", "+962", "+963", "+964", "+965", "+966", "+967", "+968",
            "+970", "+971", "+972", "+973", "+974", "+975", "+976", "+977", "+978", "+979", "+992", "+993", "+994", "+995", "+996", "+998"
        ]
        
        # Ordenar indicativos por comprimento (do maior para o menor) para evitar correspondências parciais
        indicativos_ordenados = sorted(indicativos, key=len, reverse=True)
        
        telefones_encontrados = []
        
        # Padrão genérico para capturar números de telefone
        # Captura números com: +351 123 456 789, 00351 123456789, (21) 1234-5678, 21 1234 5678, etc.
        padrao_telefone = r'''
            (?:                                # Início do grupo não capturador
            \+\d{1,4}                         # Código internacional com +
            |                                 # OU
            00\d{1,4}                         # Código internacional com 00
            |                                 # OU
            \(\d{2,4}\)                       # Código de área entre parênteses
            |                                 # OU
            \b\d{2,4}                         # Código de área sem parênteses
            )                                 # Fim do grupo
            (?:                               # Grupo para separadores e dígitos
            [\s\-\.\/]*                       # Separadores opcionais
            \d                                # Um dígito
            ){4,15}                           # De 4 a 15 dígitos adicionais
        '''
        
        # Encontrar todas as possíveis sequências que parecem números de telefone
        possiveis_telefones = re.findall(padrao_telefone, conteudo, re.VERBOSE)
        
        # Filtrar e validar os números encontrados
        for telefone in possiveis_telefones:
            # Limpar o telefone: remover espaços extras e normalizar
            telefone_limpo = telefone.strip()
            
            # Verificar se começa com um dos indicativos válidos
            for indicativo in indicativos_ordenados:
                if telefone_limpo.startswith(indicativo):
                    # Contar apenas dígitos (incluindo o + para indicativos internacionais)
                    if indicativo.startswith('+'):
                        # Para indicativos com +, contar o + como parte do número
                        digitos_total = len(re.sub(r'[^\d\+]', '', telefone_limpo))
                    else:
                        digitos_total = len(re.sub(r'\D', '', telefone_limpo))
                    
                    # Verificar se tem no máximo 15 dígitos (ou 15 caracteres incluindo o +)
                    if indicativo.startswith('+'):
                        if len(telefone_limpo.replace(' ', '')) <= 16:  # + seguido de até 15 dígitos
                            telefones_encontrados.append(telefone_limpo)
                            break
                    else:
                        if digitos_total <= 15:
                            telefones_encontrados.append(telefone_limpo)
                            break
            
            # Também verificar formatos específicos comuns
            formatos_especificos = [
                # Portugal: +351 XXX XXX XXX
                r'\+\s*351\s*\d{3}\s*\d{3}\s*\d{3}',
                # Portugal: 00351 XXX XXX XXX
                r'00\s*351\s*\d{3}\s*\d{3}\s*\d{3}',
                # Brasil: (XX) XXXX-XXXX
                r'\(\d{2}\)\s*\d{4,5}\s*[-\.]?\s*\d{4}',
                # Brasil: XX XXXX-XXXX
                r'\b\d{2}\s*\d{4,5}\s*[-\.]?\s*\d{4}',
                # Internacional genérico: +XXX XXXX XXXX
                r'\+\s*\d{1,3}\s*\d{4,}\s*\d{4,}',
                # Números com hífens e pontos
                r'\b\d{2,4}[-\s\.]?\d{3,4}[-\s\.]?\d{3,4}\b',
            ]
            
            for formato in formatos_especificos:
                if re.match(formato, telefone_limpo):
                    # Extrair apenas dígitos para contagem
                    digitos = re.sub(r'\D', '', telefone_limpo)
                    if 9 <= len(digitos) <= 15:
                        # Verificar se começa com indicativo válido (após remover + ou 00)
                        num_para_validar = telefone_limpo
                        if telefone_limpo.startswith('+'):
                            num_para_validar = telefone_limpo[1:]
                        elif telefone_limpo.startswith('00'):
                            num_para_validar = telefone_limpo[2:]
                        
                        for indicativo in indicativos_ordenados:
                            indicativo_limpo = indicativo.replace('+', '')
                            if num_para_validar.replace(' ', '').startswith(indicativo_limpo):
                                if telefone_limpo not in telefones_encontrados:
                                    telefones_encontrados.append(telefone_limpo)
                                break
        
        # Remover duplicados
        telefones_unicos = []
        for tel in telefones_encontrados:
            if tel not in telefones_unicos:
                telefones_unicos.append(tel)
        
        return telefones_unicos[:30]  # Limitar a 30 resultados
        
    except Exception as e:
        print(f"Erro ao extrair telefones: {e}")
        return []


def analisar_forms(html):
    """Analisa formulários na página"""
    if not html:
        return ["Não foi possível analisar formulários - conteúdo vazio"]
    
    try:
        soup = BeautifulSoup(html, 'html.parser')
        forms = soup.find_all('form')
        
        if not forms:
            return ["Nenhum formulário encontrado"]
        
        alertas = []
        for i, form in enumerate(forms, 1):
            action = form.get('action', '').strip()
            method = form.get('method', 'get').strip().lower()
            
            if not action:
                alertas.append(f"Formulário {i}: Sem ação definida (action)")
            
            if method not in ['get', 'post']:
                alertas.append(f"Formulário {i}: Método '{method}' pode não ser seguro")
            
            # Verificar inputs sensíveis sem proteção
            inputs = form.find_all('input')
            for inp in inputs:
                inp_type = inp.get('type', '').lower()
                if inp_type == 'password' and method == 'get':
                    alertas.append(f"Formulário {i}: Senha transmitida via GET (inseguro)")
        
        return alertas if alertas else ["Formulários parecem OK"]
    except Exception as e:
        return [f"Erro ao analisar formulários: {str(e)}"]


def verificar_um_link(url_link):
    """Verifica um único link (usado com threads)"""
    try:
        response = requests.head(url_link, timeout=3, allow_redirects=True)
        if response.status_code >= 400:
            return url_link
    except:
        return url_link
    return None


def verificar_links_quebrados(url, html):
    """Verifica links quebrados usando threads"""
    if not html:
        return []
    
    try:
        soup = BeautifulSoup(html, 'html.parser')
        links = soup.find_all('a', href=True)
        
        # Limitar a verificação a 30 links para não demorar muito
        links_para_verificar = []
        for link in links[:30]:
            href = link.get('href')
            if href and not href.startswith(('#', 'javascript:', 'mailto:', 'tel:')):
                full_url = urljoin(url, href)
                if full_url.startswith(('http://', 'https://')):
                    links_para_verificar.append(full_url)
        
        quebrados = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = {executor.submit(verificar_um_link, link): link for link in links_para_verificar}
            
            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                if result:
                    quebrados.append(result)
        
        return quebrados[:10]
    except Exception as e:
        print(f"Erro ao verificar links: {e}")
        return []


def detectar_redes_sociais(html):
    """Detecta links para redes sociais"""
    if not html:
        return []
    
    redes = {
        'facebook.com': 'Facebook',
        'instagram.com': 'Instagram',
        'linkedin.com': 'LinkedIn',
        'twitter.com': 'Twitter/X',
        'youtube.com': 'YouTube',
        'tiktok.com': 'TikTok',
        'pinterest.com': 'Pinterest',
        'whatsapp.com': 'WhatsApp'
    }
    
    encontradas = []
    for dominio, nome in redes.items():
        if dominio in html:
            encontradas.append(nome)
    
    return encontradas


def detectar_tecnologias(html):
    """Detecta tecnologias usadas no site"""
    if not html:
        return ["Não foi possível detectar tecnologias"]
    
    tecnologias = []
    html_lower = html.lower()
    
    # CMS
    cms_patterns = {
        'wordpress': ['wp-content', 'wordpress', 'wp-json'],
        'joomla': ['joomla', 'Joomla!'],
        'drupal': ['drupal'],
        'shopify': ['shopify'],
        'wix': ['wix.com', 'wixpress'],
        'prestashop': ['prestashop']
    }
    
    for tech, patterns in cms_patterns.items():
        if any(pattern in html_lower for pattern in patterns):
            tecnologias.append(tech.capitalize())
    
    # Frameworks JavaScript
    if 'react' in html_lower or 'react-dom' in html_lower:
        tecnologias.append('React')
    if 'angular' in html_lower:
        tecnologias.append('Angular')
    if 'vue' in html_lower:
        tecnologias.append('Vue.js')
    if 'jquery' in html_lower:
        tecnologias.append('jQuery')
    
    # CSS Frameworks
    if 'bootstrap' in html_lower:
        tecnologias.append('Bootstrap')
    if 'tailwind' in html_lower:
        tecnologias.append('Tailwind CSS')
    
    # Servidores/Analytics
    if 'google-analytics' in html_lower:
        tecnologias.append('Google Analytics')
    if 'cloudflare' in html_lower:
        tecnologias.append('Cloudflare')
    
    return tecnologias if tecnologias else ["Tecnologias não identificadas"]


@lru_cache(maxsize=32)
def obter_whois(dominio):
    """Obtém informações WHOIS com cache"""
    try:
        import signal
        
        class TimeoutException(Exception):
            pass
        
        def timeout_handler(signum, frame):
            raise TimeoutException()
        
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(10)
        
        try:
            w = whois.whois(dominio)
            signal.alarm(0)
            
            return {
                "registrar": w.registrar if w.registrar else "Não disponível",
                "creation_date": str(w.creation_date[0] if isinstance(w.creation_date, list) else w.creation_date) if w.creation_date else "Não disponível",
                "expiration_date": str(w.expiration_date[0] if isinstance(w.expiration_date, list) else w.expiration_date) if w.expiration_date else "Não disponível",
                "country": w.country if w.country else "Não disponível"
            }
        except TimeoutException:
            return {"erro": "Timeout na consulta WHOIS"}
        except Exception as e:
            return {"erro": f"Erro WHOIS: {str(e)}"}
        
    except ImportError:
        try:
            w = whois.whois(dominio)
            return {
                "registrar": w.registrar if w.registrar else "Não disponível",
                "creation_date": str(w.creation_date[0] if isinstance(w.creation_date, list) else w.creation_date) if w.creation_date else "Não disponível",
                "expiration_date": str(w.expiration_date[0] if isinstance(w.expiration_date, list) else w.expiration_date) if w.expiration_date else "Não disponível",
                "country": w.country if w.country else "Não disponível"
            }
        except Exception as e:
            return {"erro": f"Erro WHOIS: {str(e)}"}


def analisar_robots(url):
    """Analisa robots.txt"""
    try:
        parsed = urlparse(url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        
        response = requests.get(robots_url, timeout=5)
        if response.status_code == 200:
            return response.text[:1000]
        else:
            return "robots.txt não encontrado (status: {})".format(response.status_code)
    except Exception as e:
        return f"robots.txt não acessível: {str(e)}"


def verificar_pagina_familia(base_url, pagina):
    """Verifica uma página específica da família"""
    try:
        full_url = urljoin(base_url, pagina)
        response = requests.get(full_url, timeout=5)
        return full_url if response.status_code == 200 else None
    except:
        return None


def paginas_familia(url):
    """Verifica páginas comuns usando threads"""
    paginas_comuns = [
        "/", "/about", "/about-us", "/sobre", "/contact", "/contact-us", 
        "/contacts", "/contato", "/privacy", "/privacy-policy", 
        "/privacidade", "/terms", "/terms-of-service", "/termos"
    ]
    
    encontradas = []
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = []
        for pagina in paginas_comuns:
            futures.append(executor.submit(verificar_pagina_familia, url, pagina))
        
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            if result:
                encontradas.append(result)
    
    return encontradas[:8]


def analisar(url):
    """Função principal de análise"""
    print(f"Iniciando análise de: {url}")
    
    resultado = {
        "URL": url,
        "Status": "Iniciando análise...",
        "Erros": []
    }
    
    try:
        parsed = urlparse(url)
        if not parsed.scheme:
            url = "http://" + url
            parsed = urlparse(url)
        
        dominio = parsed.netloc
        if not dominio:
            resultado["Erros"].append("URL inválida")
            resultado["Status"] = "Erro"
            return resultado
        
        resultado["Dominio"] = dominio
        resultado["HTTPS"] = url.startswith("https")
        
        # Obter IP
        try:
            resultado["IP"] = socket.gethostbyname(dominio)
        except socket.gaierror:
            resultado["IP"] = "Não resolvido"
            resultado["Erros"].append("Domínio não resolve para IP")
        
        # Obter conteúdo
        print("Obtendo conteúdo principal...")
        conteudo = obter_conteudo_completo(url)
        
        if not conteudo or len(conteudo) < 100:
            resultado["Erros"].append("Não foi possível obter conteúdo da página ou conteúdo insuficiente")
            resultado["Status"] = "Conteúdo não disponível"
        
        # Análises que dependem do conteúdo
        emails_encontrados = []
        telefones_encontrados = []
        redes_sociais = []
        tecnologias_detectadas = []
        alertas_formularios = []
        
        if conteudo and len(conteudo) >= 100:
            print("Extraindo informações do conteúdo...")
            emails_encontrados = extrair_emails(conteudo)
            telefones_encontrados = extrair_telefones(conteudo)
            redes_sociais = detectar_redes_sociais(conteudo)
            tecnologias_detectadas = detectar_tecnologias(conteudo)
            
            html_content = conteudo.split('\n')[0] if '\n' in conteudo else conteudo
            alertas_formularios = analisar_forms(html_content)
        
        resultado["Emails Encontrados"] = emails_encontrados
        resultado["Telefones Encontrados"] = telefones_encontrados
        resultado["Redes Sociais"] = redes_sociais
        resultado["Tecnologias"] = tecnologias_detectadas
        resultado["Alertas Formularios"] = alertas_formularios
        
        # Análises em paralelo
        print("Realizando análises paralelas...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            future_whois = executor.submit(obter_whois, dominio)
            future_robots = executor.submit(analisar_robots, url)
            future_paginas = executor.submit(paginas_familia, url)
            
            future_links = None
            if conteudo and len(conteudo) >= 100:
                future_links = executor.submit(verificar_links_quebrados, url, conteudo)
            
            try:
                resultado["WHOIS"] = future_whois.result(timeout=20)
            except:
                resultado["WHOIS"] = {"erro": "Timeout ou erro na consulta WHOIS"}
            
            try:
                resultado["robots.txt"] = future_robots.result(timeout=10)
            except:
                resultado["robots.txt"] = "Não foi possível acessar robots.txt"
            
            try:
                resultado["Paginas_Familia"] = future_paginas.result(timeout=15)
            except:
                resultado["Paginas_Familia"] = []
            
            if future_links:
                try:
                    links_quebrados = future_links.result(timeout=20)
                    resultado["Links Quebrados"] = links_quebrados
                except:
                    resultado["Links Quebrados"] = []
            else:
                resultado["Links Quebrados"] = []
        
        # Calcular score de segurança
        score = 100
        penalidades = []
        
        if not resultado["HTTPS"]:
            score -= 30
            penalidades.append("-30: Site não usa HTTPS")
        
        links_quebrados = resultado.get("Links Quebrados", [])
        if links_quebrados:
            penalidade_links = min(20, len(links_quebrados) * 2)
            score -= penalidade_links
            penalidades.append(f"-{penalidade_links}: {len(links_quebrados)} link(s) quebrado(s)")
        
        alertas = resultado.get("Alertas Formularios", [])
        alertas_reais = []
        for alerta in alertas:
            if isinstance(alerta, str):
                if ("sem ação" in alerta.lower() or 
                    "sem método" in alerta.lower() or 
                    "inseguro" in alerta.lower() or
                    "senha" in alerta.lower() and "get" in alerta.lower()):
                    alertas_reais.append(alerta)
        
        if alertas_reais:
            score -= 15
            penalidades.append("-15: Problemas em formulários")
        
        if not conteudo or len(conteudo) < 100:
            score -= 20
            penalidades.append("-20: Conteúdo insuficiente ou não acessível")
        
        if resultado["HTTPS"]:
            score += 10
            penalidades.append("+10: Site usa HTTPS")
        
        techs = resultado.get("Tecnologias", [])
        if "React" in techs or "Angular" in techs or "Vue.js" in techs:
            score += 5
            penalidades.append("+5: Usa framework JavaScript moderno")
        
        score = max(0, min(100, score))
        
        resultado["Score de Seguranca"] = score
        resultado["Penalidades_Bonus"] = penalidades
        
        # Classificar score
        if score >= 85:
            resultado["Classificacao"] = "Alta Segurança"
        elif score >= 70:
            resultado["Classificacao"] = "Segurança Boa"
        elif score >= 50:
            resultado["Classificacao"] = "Segurança Moderada"
        elif score >= 30:
            resultado["Classificacao"] = "Baixa Segurança"
        else:
            resultado["Classificacao"] = "Segurança Crítica"
        
        resultado["Status"] = "Análise completa"
        
        resultado["Resumo_Score"] = {
            "Base": 100,
            "Penalidades": len([p for p in penalidades if p.startswith("-")]),
            "Bonus": len([p for p in penalidades if p.startswith("+")]),
            "Final": score
        }
        
        print(f"Análise finalizada! Score: {score}/100")
        
    except Exception as e:
        resultado["Status"] = "Erro durante análise"
        resultado["Erros"].append(f"Erro geral: {str(e)}")
        print(f"Erro na análise: {e}")
        resultado["Score de Seguranca"] = 50
        resultado["Classificacao"] = "Análise Parcial"
    
    return resultado


def analisar_rapido(url):
    """Versão simplificada para testes"""
    resultado = {
        "URL": url,
        "Status": "Teste rápido",
        "HTTPS": url.startswith("https"),
        "Emails Encontrados": [],
        "Telefones Encontrados": [],
        "Tecnologias": ["Teste rápido - dados limitados"],
        "Redes Sociais": [],
        "Links Quebrados": [],
        "Alertas Formularios": ["Teste rápido - formulários não analisados"],
        "WHOIS": {"info": "Teste rápido - WHOIS não consultado"},
        "robots.txt": "Teste rápido - robots.txt não verificado"
    }
    
    try:
        parsed = urlparse(url)
        dominio = parsed.netloc if parsed.netloc else url
        
        resultado["Dominio"] = dominio
        
        try:
            resultado["IP"] = socket.gethostbyname(dominio)
        except:
            resultado["IP"] = "Não resolvido"
        
        score = 50
        
        if resultado["HTTPS"]:
            score += 20
        
        score = max(0, min(100, score))
        
        resultado["Score de Seguranca"] = score
        
        if score >= 60:
            resultado["Classificacao"] = "Segurança Boa (Teste Rápido)"
        elif score >= 40:
            resultado["Classificacao"] = "Segurança Moderada (Teste Rápido)"
        else:
            resultado["Classificacao"] = "Baixa Segurança (Teste Rápido)"
        
    except Exception as e:
        resultado["Erros"] = [f"Erro no teste rápido: {str(e)}"]
        resultado["Score de Seguranca"] = 50
        resultado["Classificacao"] = "Teste Rápido com Erro"
    
    return resultado