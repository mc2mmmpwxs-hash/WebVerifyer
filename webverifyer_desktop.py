import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import time
import queue
from datetime import datetime

# Importar funções do engine otimizado
from engine import analisar, analisar_rapido


class WebVerifyerApp:

    def __init__(self, root):
        self.root = root
        self.root.title("WebVerifyer - Professional Website Analyzer")
        self.root.geometry("1200x850")
        self.root.configure(bg="#f0f4f8")
        
        # Configurar ícone e tema
        try:
            self.root.iconbitmap('icon.ico')
        except:
            pass
        
        # Variáveis de controle
        self.cancelar = False
        self.pausa = False
        self.analise_thread = None
        self.progress_queue = queue.Queue()
        self.resultado = None
        
        # Variáveis de controle de análise
        self.modo_rapido = tk.BooleanVar(value=False)
        self.limitar_resultados = tk.BooleanVar(value=True)
        
        self.criar_estilos()
        self.criar_interface()
        
        # Iniciar monitor da fila de progresso
        self.monitorar_progresso()

    def criar_estilos(self):
        style = ttk.Style()
        
        # Configurar tema
        style.theme_use('clam')
        
        # Configurar cores
        style.configure("TFrame", background="#f0f4f8")
        style.configure("Header.TLabel", font=("Segoe UI", 22, "bold"), 
                       background="#f0f4f8", foreground="#2c3e50")
        style.configure("Normal.TLabel", font=("Segoe UI", 10), 
                       background="#f0f4f8", foreground="#34495e")
        style.configure("TButton", font=("Segoe UI", 10, "bold"))
        style.configure("Red.TButton", font=("Segoe UI", 10, "bold"), 
                       foreground="white", background="#e74c3c")
        style.configure("Green.TButton", font=("Segoe UI", 10, "bold"), 
                       foreground="white", background="#2ecc71")
        
        # Configurar notebook
        style.configure("TNotebook", background="#f0f4f8")
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), 
                       padding=[10, 5])

    def criar_interface(self):
        # Container principal
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Cabeçalho
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(
            header_frame,
            text="🔍 WebVerifyer - Professional Website Analyzer",
            style="Header.TLabel"
        ).pack(side=tk.LEFT)
        
        # Versão
        ttk.Label(
            header_frame,
            text="v2.0 • Optimized Engine",
            style="Normal.TLabel"
        ).pack(side=tk.RIGHT)
        
        # Painel de entrada
        input_panel = ttk.LabelFrame(main_container, text=" Website Analysis", 
                                    padding=15)
        input_panel.pack(fill=tk.X, pady=(0, 15))
        
        # URL input
        url_frame = ttk.Frame(input_panel)
        url_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(url_frame, text="Website URL:", 
                 style="Normal.TLabel").pack(side=tk.LEFT, padx=(0, 10))
        
        self.url_entry = ttk.Entry(url_frame, width=80, font=("Segoe UI", 11))
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.url_entry.insert(0, "https://")
        
        # Botões de controle
        btn_frame = ttk.Frame(input_panel)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.btn_start = ttk.Button(btn_frame, text="▶ Start Analysis", 
                                   command=self.executar_analise, 
                                   style="Green.TButton")
        self.btn_start.pack(side=tk.LEFT, padx=(0, 10))
        
        self.btn_cancel = ttk.Button(btn_frame, text="✖ Cancel", 
                                    command=self.cancelar_analise,
                                    state=tk.DISABLED, 
                                    style="Red.TButton")
        self.btn_cancel.pack(side=tk.LEFT, padx=(0, 10))
        
        self.btn_export = ttk.Button(btn_frame, text="📁 Export Report", 
                                    command=self.exportar_relatorio,
                                    state=tk.DISABLED)
        self.btn_export.pack(side=tk.LEFT, padx=(0, 10))
        
        # Progresso
        self.progress_frame = ttk.Frame(input_panel)
        self.progress_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.progress_label = ttk.Label(self.progress_frame, 
                                       text="Ready for analysis", 
                                       style="Normal.TLabel")
        self.progress_label.pack(side=tk.LEFT)
        
        self.progress_bar = ttk.Progressbar(self.progress_frame, 
                                          mode='indeterminate', 
                                          length=200)
        
        # Opções de análise
        options_panel = ttk.LabelFrame(main_container, text=" Analysis Options", 
                                      padding=15)
        options_panel.pack(fill=tk.X, pady=(0, 15))
        
        # Checkboxes principais
        check_frame = ttk.Frame(options_panel)
        check_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.opt_emails = tk.BooleanVar(value=True)
        self.opt_phones = tk.BooleanVar(value=True)
        self.opt_links = tk.BooleanVar(value=True)
        self.opt_social = tk.BooleanVar(value=True)
        self.opt_tech = tk.BooleanVar(value=True)
        self.opt_whois = tk.BooleanVar(value=True)
        self.opt_forms = tk.BooleanVar(value=True)
        self.opt_robots = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(check_frame, text="📧 Emails", 
                       variable=self.opt_emails).grid(row=0, column=0, 
                                                     padx=15, pady=5, sticky=tk.W)
        ttk.Checkbutton(check_frame, text="📞 Phone Numbers", 
                       variable=self.opt_phones).grid(row=0, column=1, 
                                                     padx=15, pady=5, sticky=tk.W)
        ttk.Checkbutton(check_frame, text="🔗 Broken Links", 
                       variable=self.opt_links).grid(row=0, column=2, 
                                                     padx=15, pady=5, sticky=tk.W)
        ttk.Checkbutton(check_frame, text="👥 Social Media", 
                       variable=self.opt_social).grid(row=0, column=3, 
                                                     padx=15, pady=5, sticky=tk.W)
        ttk.Checkbutton(check_frame, text="⚙ Technologies", 
                       variable=self.opt_tech).grid(row=1, column=0, 
                                                   padx=15, pady=5, sticky=tk.W)
        ttk.Checkbutton(check_frame, text="🌐 WHOIS Info", 
                       variable=self.opt_whois).grid(row=1, column=1, 
                                                    padx=15, pady=5, sticky=tk.W)
        ttk.Checkbutton(check_frame, text="📝 Forms Analysis", 
                       variable=self.opt_forms).grid(row=1, column=2, 
                                                    padx=15, pady=5, sticky=tk.W)
        ttk.Checkbutton(check_frame, text="🤖 Robots.txt", 
                       variable=self.opt_robots).grid(row=1, column=3, 
                                                     padx=15, pady=5, sticky=tk.W)
        
        # Opções avançadas
        adv_frame = ttk.Frame(options_panel)
        adv_frame.pack(fill=tk.X)
        
        ttk.Checkbutton(adv_frame, text="🚀 Quick Analysis Mode", 
                       variable=self.modo_rapido,
                       command=self.atualizar_modo_rapido).pack(side=tk.LEFT, 
                                                              padx=(0, 20))
        
        ttk.Checkbutton(adv_frame, text="📊 Limit Results (Faster)", 
                       variable=self.limitar_resultados).pack(side=tk.LEFT)
        
        # Painel de resultados
        results_frame = ttk.Frame(main_container)
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Painel esquerdo - Score e Status
        left_panel = ttk.Frame(results_frame, width=300)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        
        # Score Card
        score_card = ttk.LabelFrame(left_panel, text=" Security Score", 
                                   padding=20)
        score_card.pack(fill=tk.X, pady=(0, 15))
        
        self.score_value = tk.StringVar(value="--")
        self.score_label = ttk.Label(
            score_card,
            textvariable=self.score_value,
            font=("Segoe UI", 48, "bold"),
            foreground="#7f8c8d"
        )
        self.score_label.pack()
        
        self.risk_label = ttk.Label(
            score_card,
            text="Awaiting analysis",
            font=("Segoe UI", 12),
            foreground="#95a5a6"
        )
        self.risk_label.pack()
        
        self.risk_desc = ttk.Label(
            score_card,
            text="Start an analysis to see results",
            font=("Segoe UI", 10),
            foreground="#bdc3c7",
            wraplength=250
        )
        self.risk_desc.pack(pady=(10, 0))
        
        # Status Card
        status_card = ttk.LabelFrame(left_panel, text=" Analysis Status", 
                                    padding=15)
        status_card.pack(fill=tk.X)
        
        self.status_text = scrolledtext.ScrolledText(
            status_card,
            height=8,
            font=("Consolas", 9),
            bg="#f8f9fa",
            wrap=tk.WORD
        )
        self.status_text.pack(fill=tk.BOTH, expand=True)
        
        # Painel direito - Resultados detalhados
        right_panel = ttk.Frame(results_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Notebook com abas
        self.notebook = ttk.Notebook(right_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Aba de Resumo
        self.tab_summary = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_summary, text="📋 Summary")
        
        self.summary_text = scrolledtext.ScrolledText(
            self.tab_summary,
            font=("Segoe UI", 10),
            bg="white",
            wrap=tk.WORD
        )
        self.summary_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Aba de Relatório Técnico
        self.tab_details = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_details, text="🔧 Technical Report")
        
        self.details_text = scrolledtext.ScrolledText(
            self.tab_details,
            font=("Consolas", 10),
            bg="white",
            wrap=tk.WORD
        )
        self.details_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Aba de JSON
        self.tab_json = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_json, text="📄 JSON Data")
        
        self.json_text = scrolledtext.ScrolledText(
            self.tab_json,
            font=("Consolas", 9),
            bg="#2c3e50",
            fg="#ecf0f1",
            wrap=tk.WORD
        )
        self.json_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status bar
        self.status_bar = ttk.Frame(main_container, height=25)
        self.status_bar.pack(fill=tk.X, pady=(15, 0))
        
        self.status_label = ttk.Label(
            self.status_bar,
            text="Ready • Enter a URL and click Start Analysis",
            style="Normal.TLabel"
        )
        self.status_label.pack(side=tk.LEFT)
        
        self.time_label = ttk.Label(
            self.status_bar,
            text="",
            style="Normal.TLabel"
        )
        self.time_label.pack(side=tk.RIGHT)

    def atualizar_modo_rapido(self):
        """Atualiza opções quando modo rápido é ativado/desativado"""
        if self.modo_rapido.get():
            # No modo rápido, desativa verificações demoradas
            self.opt_links.set(False)
            self.opt_whois.set(False)
            self.opt_forms.set(False)
            self.opt_robots.set(False)
            
            # Desabilita checkboxes
            for widget in self.root.winfo_children():
                try:
                    if "Broken Links" in str(widget):
                        widget.configure(state=tk.DISABLED)
                    elif "WHOIS Info" in str(widget):
                        widget.configure(state=tk.DISABLED)
                    elif "Forms Analysis" in str(widget):
                        widget.configure(state=tk.DISABLED)
                    elif "Robots.txt" in str(widget):
                        widget.configure(state=tk.DISABLED)
                except:
                    pass
        else:
            # Reativa todos os checkboxes
            for widget in self.root.winfo_children():
                try:
                    widget.configure(state=tk.NORMAL)
                except:
                    pass

    def monitorar_progresso(self):
        """Monitora a fila de progresso e atualiza a interface"""
        try:
            while True:
                msg = self.progress_queue.get_nowait()
                if msg == "ANALISE_COMPLETA":
                    self.finalizar_analise()
                elif isinstance(msg, str):
                    self.atualizar_status(msg)
                elif isinstance(msg, dict) and "progresso" in msg:
                    self.atualizar_progresso_detalhado(msg)
        except queue.Empty:
            pass
        
        self.root.after(100, self.monitorar_progresso)

    def atualizar_status(self, mensagem):
        """Atualiza a barra de status"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_label.config(text=f"{timestamp} • {mensagem}")
        
        # Adiciona ao log de status
        self.status_text.insert(tk.END, f"[{timestamp}] {mensagem}\n")
        self.status_text.see(tk.END)
        
        # Atualiza tempo decorrido
        if hasattr(self, 'inicio_analise'):
            decorrido = time.time() - self.inicio_analise
            self.time_label.config(text=f"Time: {decorrido:.1f}s")

    def atualizar_progresso_detalhado(self, dados):
        """Atualiza progresso detalhado"""
        etapa = dados.get("etapa", "")
        percentual = dados.get("percentual", 0)
        
        if etapa:
            self.atualizar_status(f"{etapa}...")

    def iniciar_analise_ui(self):
        """Prepara a UI para iniciar análise"""
        self.cancelar = False
        self.pausa = False
        self.resultado = None
        
        # Limpar resultados anteriores
        self.summary_text.delete(1.0, tk.END)
        self.details_text.delete(1.0, tk.END)
        self.json_text.delete(1.0, tk.END)
        self.status_text.delete(1.0, tk.END)
        
        # Atualizar botões
        self.btn_start.config(state=tk.DISABLED)
        self.btn_cancel.config(state=tk.NORMAL)
        self.btn_export.config(state=tk.DISABLED)
        
        # Iniciar barra de progresso
        self.progress_bar.pack(side=tk.RIGHT, padx=(10, 0))
        self.progress_bar.start()
        
        # Marcar início da análise
        self.inicio_analise = time.time()
        self.atualizar_status("Starting analysis...")

    def executar_analise(self):
        """Inicia a análise em thread separada"""
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showwarning("Warning", "Please enter a website URL")
            return
        
        # Validar URL
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
            self.url_entry.delete(0, tk.END)
            self.url_entry.insert(0, url)
        
        # Preparar UI
        self.iniciar_analise_ui()
        
        # Criar e iniciar thread de análise
        self.analise_thread = threading.Thread(
            target=self.processar_analise,
            args=(url,),
            daemon=True
        )
        self.analise_thread.start()

    def processar_analise(self, url):
        """Processa a análise (executado em thread separada)"""
        try:
            self.progress_queue.put("Connecting to website...")
            
            # Escolher função de análise baseado no modo
            if self.modo_rapido.get():
                self.progress_queue.put("Quick analysis mode activated")
                resultado = analisar_rapido(url)
            else:
                # Análise completa com opções selecionadas
                resultado = analisar(url)
            
            if self.cancelar:
                self.progress_queue.put("Analysis cancelled")
                return
            
            # Processar resultado
            self.progress_queue.put("Processing results...")
            self.resultado = self.filtrar_resultados(resultado)
            
            # Sinalizar conclusão
            self.progress_queue.put("ANALISE_COMPLETA")
            
        except Exception as e:
            self.progress_queue.put(f"Error: {str(e)}")
            self.progress_queue.put("ANALISE_COMPLETA")

    def filtrar_resultados(self, resultado):
        """Filtra resultados baseado nas opções selecionadas"""
        filtrado = {
            "URL": resultado.get("URL", ""),
            "Dominio": resultado.get("Dominio", ""),
            "HTTPS": resultado.get("HTTPS", False),
            "IP": resultado.get("IP", "Unknown"),
            "Score de Seguranca": resultado.get("Score de Seguranca", 0),
            "Classificacao": resultado.get("Classificacao", "Unknown"),
            "Status": resultado.get("Status", "Completed"),
            "Erros": resultado.get("Erros", [])
        }
        
        # Adicionar apenas os campos selecionados
        if self.opt_emails.get():
            filtrado["Emails"] = resultado.get("Emails Encontrados", [])
        
        if self.opt_phones.get():
            filtrado["Phone Numbers"] = resultado.get("Telefones Encontrados", [])
        
        if self.opt_links.get():
            filtrado["Broken Links"] = resultado.get("Links Quebrados", [])
        
        if self.opt_social.get():
            filtrado["Social Media"] = resultado.get("Redes Sociais", [])
        
        if self.opt_tech.get():
            filtrado["Technologies"] = resultado.get("Tecnologias", [])
        
        if self.opt_whois.get():
            filtrado["WHOIS"] = resultado.get("WHOIS", {})
        
        if self.opt_forms.get():
            filtrado["Forms Analysis"] = resultado.get("Alertas Formularios", [])
        
        if self.opt_robots.get():
            filtrado["robots.txt"] = resultado.get("robots.txt", "")
        
        if "Paginas_Familia" in resultado:
            filtrado["Related Pages"] = resultado.get("Paginas_Familia", [])
        
        return filtrado

    def finalizar_analise(self):
        """Finaliza a análise e exibe resultados"""
        # Parar barra de progresso
        self.progress_bar.stop()
        self.progress_bar.pack_forget()
        
        # Atualizar botões
        self.btn_start.config(state=tk.NORMAL)
        self.btn_cancel.config(state=tk.DISABLED)
        self.btn_export.config(state=tk.NORMAL)
        
        if self.resultado:
            # Atualizar score
            score = self.resultado.get("Score de Seguranca", 0)
            self.atualizar_score_visual(score)
            
            # Gerar resumo
            self.gerar_resumo()
            
            # Gerar relatório técnico
            self.gerar_relatorio_tecnico()
            
            # Mostrar JSON
            self.mostrar_json()
            
            tempo_total = time.time() - self.inicio_analise
            self.atualizar_status(f"Analysis completed in {tempo_total:.1f} seconds")
        else:
            self.atualizar_status("Analysis completed with no results")

    def atualizar_score_visual(self, score):
        """Atualiza visualização do score"""
        self.score_value.set(f"{score}")
        
        if score >= 80:
            cor = "#27ae60"
            nivel = "SAFE"
            desc = "This website appears to be secure and well-maintained."
        elif score >= 60:
            cor = "#f39c12"
            nivel = "MODERATE RISK"
            desc = "This website requires caution. Some issues detected."
        elif score >= 40:
            cor = "#e67e22"
            nivel = "HIGH RISK"
            desc = "Multiple security concerns detected. Use with caution."
        else:
            cor = "#e74c3c"
            nivel = "CRITICAL RISK"
            desc = "Significant security issues detected. Avoid using this website."
        
        self.score_label.config(foreground=cor)
        self.risk_label.config(text=nivel, foreground=cor)
        self.risk_desc.config(text=desc, foreground=cor)

    def gerar_resumo(self):
        """Gera resumo formatado dos resultados"""
        resumo = f"""=== WEBSITE ANALYSIS REPORT ===
URL: {self.resultado.get('URL', 'N/A')}
Domain: {self.resultado.get('Dominio', 'N/A')}
IP Address: {self.resultado.get('IP', 'N/A')}
HTTPS Enabled: {'✅ Yes' if self.resultado.get('HTTPS') else '❌ No'}
Security Score: {self.resultado.get('Score de Seguranca', 0)}/100
Risk Level: {self.resultado.get('Classificacao', 'Unknown')}

=== KEY FINDINGS ===
"""

        # Adicionar descobertas principais
        if self.opt_emails.get() and 'Emails' in self.resultado:
            emails = self.resultado['Emails']
            resumo += f"Emails Found: {len(emails)}\n"
            if emails:
                resumo += "  • " + "\n  • ".join(emails[:3]) + "\n"
        
        if self.opt_phones.get() and 'Phone Numbers' in self.resultado:
            phones = self.resultado['Phone Numbers']
            resumo += f"Phone Numbers: {len(phones)}\n"
            if phones:
                resumo += "  • " + "\n  • ".join(phones[:3]) + "\n"
        
        if self.opt_tech.get() and 'Technologies' in self.resultado:
            tech = self.resultado['Technologies']
            resumo += f"Technologies: {', '.join(tech) if tech else 'None detected'}\n"
        
        if self.opt_social.get() and 'Social Media' in self.resultado:
            social = self.resultado['Social Media']
            resumo += f"Social Media: {', '.join(social) if social else 'None detected'}\n"
        
        if 'Erros' in self.resultado and self.resultado['Erros']:
            resumo += f"\n=== WARNINGS ===\n"
            for erro in self.resultado['Erros']:
                resumo += f"⚠ {erro}\n"
        
        # Adicionar recomendações baseadas no score
        score = self.resultado.get('Score de Seguranca', 0)
        resumo += f"\n=== RECOMMENDATIONS ===\n"
        
        if score < 60:
            resumo += "1. Enable HTTPS encryption\n"
            resumo += "2. Fix broken links\n"
            resumo += "3. Ensure contact forms are secure\n"
            resumo += "4. Implement proper security headers\n"
        elif score < 80:
            resumo += "1. Consider implementing additional security measures\n"
            resumo += "2. Regularly check for broken links\n"
            resumo += "3. Update software components regularly\n"
        else:
            resumo += "1. Continue regular security maintenance\n"
            resumo += "2. Monitor for new vulnerabilities\n"
            resumo += "3. Keep software components updated\n"
        
        self.summary_text.delete(1.0, tk.END)
        self.summary_text.insert(1.0, resumo)

    def gerar_relatorio_tecnico(self):
        """Gera relatório técnico detalhado"""
        detalhes = "=== TECHNICAL ANALYSIS REPORT ===\n\n"
        
        # Informações básicas
        detalhes += "BASIC INFORMATION:\n"
        detalhes += f"  URL: {self.resultado.get('URL', 'N/A')}\n"
        detalhes += f"  Domain: {self.resultado.get('Dominio', 'N/A')}\n"
        detalhes += f"  IP Address: {self.resultado.get('IP', 'N/A')}\n"
        detalhes += f"  HTTPS: {'Yes' if self.resultado.get('HTTPS') else 'No'}\n"
        detalhes += f"  Analysis Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        # Resultados detalhados por categoria
        for categoria, dados in self.resultado.items():
            if categoria not in ['URL', 'Dominio', 'IP', 'HTTPS', 'Score de Seguranca', 
                               'Classificacao', 'Status', 'Erros']:
                detalhes += f"{categoria.upper()}:\n"
                
                if isinstance(dados, list):
                    if dados:
                        for item in dados:
                            detalhes += f"  • {item}\n"
                    else:
                        detalhes += "  None found\n"
                elif isinstance(dados, dict):
                    for chave, valor in dados.items():
                        detalhes += f"  {chave}: {valor}\n"
                elif isinstance(dados, str) and len(dados) > 100:
                    detalhes += f"  {dados[:100]}...\n"
                else:
                    detalhes += f"  {dados}\n"
                
                detalhes += "\n"
        
        self.details_text.delete(1.0, tk.END)
        self.details_text.insert(1.0, detalhes)

    def mostrar_json(self):
        """Mostra dados em formato JSON"""
        try:
            json_data = json.dumps(self.resultado, indent=2, ensure_ascii=False)
            self.json_text.delete(1.0, tk.END)
            self.json_text.insert(1.0, json_data)
        except:
            self.json_text.delete(1.0, tk.END)
            self.json_text.insert(1.0, "Error generating JSON data")

    def cancelar_analise(self):
        """Cancela a análise em andamento"""
        self.cancelar = True
        self.progress_queue.put("Cancelling analysis...")
        
        # Atualizar UI
        self.progress_bar.stop()
        self.progress_bar.pack_forget()
        self.btn_start.config(state=tk.NORMAL)
        self.btn_cancel.config(state=tk.DISABLED)
        self.atualizar_status("Analysis cancelled by user")

    def exportar_relatorio(self):
        """Exporta relatório para arquivo"""
        if not self.resultado:
            messagebox.showwarning("Warning", "No analysis results to export")
            return
        
        from tkinter import filedialog
        import os
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text files", "*.txt"),
                ("JSON files", "*.json"),
                ("HTML files", "*.html"),
                ("All files", "*.*")
            ],
            initialfile=f"webverifyer_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )
        
        if filename:
            try:
                ext = os.path.splitext(filename)[1].lower()
                
                if ext == '.json':
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(self.resultado, f, indent=2, ensure_ascii=False)
                elif ext == '.html':
                    self.exportar_html(filename)
                else:
                    # Exportar como texto
                    conteudo = self.summary_text.get(1.0, tk.END)
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(conteudo)
                
                messagebox.showinfo("Success", f"Report exported to:\n{filename}")
                self.atualizar_status(f"Report exported: {os.path.basename(filename)}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export report: {str(e)}")

    def exportar_html(self, filename):
        """Exporta relatório em formato HTML"""
        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>WebVerifyer Analysis Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
        .header {{ background: #2c3e50; color: white; padding: 20px; border-radius: 5px; }}
        .score {{ font-size: 48px; font-weight: bold; text-align: center; padding: 20px; }}
        .safe {{ color: #27ae60; }}
        .warning {{ color: #f39c12; }}
        .danger {{ color: #e74c3c; }}
        .section {{ margin: 20px 0; padding: 15px; border-left: 4px solid #3498db; background: #f8f9fa; }}
        .item {{ margin: 5px 0; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔍 WebVerifyer Analysis Report</h1>
        <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
    
    <div class="score {self.get_score_class()}">
        Security Score: {self.resultado.get('Score de Seguranca', 0)}/100
    </div>
    
    <h2>Analysis Summary</h2>
    <div class="section">
        <div class="item"><strong>URL:</strong> {self.resultado.get('URL', 'N/A')}</div>
        <div class="item"><strong>Domain:</strong> {self.resultado.get('Dominio', 'N/A')}</div>
        <div class="item"><strong>IP Address:</strong> {self.resultado.get('IP', 'N/A')}</div>
        <div class="item"><strong>HTTPS:</strong> {'✅ Yes' if self.resultado.get('HTTPS') else '❌ No'}</div>
    </div>
"""
        
        # Adicionar seções dinâmicas
        for categoria, dados in self.resultado.items():
            if categoria not in ['URL', 'Dominio', 'IP', 'HTTPS', 'Score de Seguranca'] and dados:
                html += f'<h2>{categoria}</h2><div class="section">'
                
                if isinstance(dados, list):
                    for item in dados:
                        html += f'<div class="item">• {item}</div>'
                elif isinstance(dados, dict):
                    for chave, valor in dados.items():
                        html += f'<div class="item"><strong>{chave}:</strong> {valor}</div>'
                else:
                    html += f'<div class="item">{dados}</div>'
                
                html += '</div>'
        
        html += """
</body>
</html>"""
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html)

    def get_score_class(self):
        """Retorna classe CSS baseada no score"""
        score = self.resultado.get('Score de Seguranca', 0)
        if score >= 80:
            return 'safe'
        elif score >= 60:
            return 'warning'
        else:
            return 'danger'


if __name__ == "__main__":
    # Configurar alta DPI para Windows
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    
    root = tk.Tk()
    app = WebVerifyerApp(root)
    root.mainloop()