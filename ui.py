import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
from PIL import Image, ImageTk
from scanner import scan_images
from hashing import calculate_phash
from comparator import find_duplicates
import os
import shutil
import json

class DuplicateFinderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("FotoDuplicada - Detector de Imagens")
        self.root.geometry("800x600")

        self.selected_path = tk.StringVar()
        self.similarity_percent = tk.DoubleVar(value=92.0)
        self.duplicates = {}

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Selection Area
        select_frame = ttk.Frame(main_frame)
        select_frame.pack(fill=tk.X, pady=10)

        ttk.Label(select_frame, text="Pasta:").pack(side=tk.LEFT)
        ttk.Entry(select_frame, textvariable=self.selected_path, width=50).pack(side=tk.LEFT, padx=10)
        ttk.Button(select_frame, text="Selecionar", command=self.browse_folder).pack(side=tk.LEFT)

        # Similarity Area
        sim_frame = ttk.Frame(main_frame)
        sim_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(sim_frame, text="Similaridade Mínima:").pack(side=tk.LEFT)
        self.sim_slider = ttk.Scale(sim_frame, from_=0, to=100, orient=tk.HORIZONTAL, 
                                    variable=self.similarity_percent, command=self.update_sim_label)
        self.sim_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.sim_label = ttk.Label(sim_frame, text=f"{self.similarity_percent.get():.1f}%")
        self.sim_label.pack(side=tk.LEFT)

        # Control Area
        ctrl_frame = ttk.Frame(main_frame)
        ctrl_frame.pack(fill=tk.X, pady=10)

        self.scan_btn = ttk.Button(ctrl_frame, text="Buscar Duplicadas", command=self.start_scan)
        self.scan_btn.pack(side=tk.LEFT)

        self.progress = ttk.Progressbar(ctrl_frame, orient=tk.HORIZONTAL, length=300, mode='determinate')
        self.progress.pack(side=tk.LEFT, padx=20)
        
        self.status_label = ttk.Label(ctrl_frame, text="Aguardando...")
        self.status_label.pack(side=tk.LEFT)

        # Results Area
        results_frame = ttk.Frame(main_frame)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.result_list = tk.Listbox(results_frame, selectmode=tk.EXTENDED)
        self.result_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.result_list.bind('<<ListboxSelect>>', self.update_preview)

        # Preview Area
        self.preview_label = ttk.Label(results_frame, text="Prévia da imagem")
        self.preview_label.pack(side=tk.RIGHT, padx=10)

        # Action Area
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=10)

        ttk.Button(action_frame, text="Deletar Selecionados", command=self.delete_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Mover para Backup", command=self.move_to_backup).pack(side=tk.LEFT, padx=5)

    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.selected_path.set(folder)

    def update_sim_label(self, event):
        self.sim_label.config(text=f"{self.similarity_percent.get():.1f}%")

    def start_scan(self):
        path = self.selected_path.get()
        if not path:
            messagebox.showwarning("Aviso", "Por favor, selecione uma pasta.")
            return

        self.scan_btn.config(state=tk.DISABLED)
        self.result_list.delete(0, tk.END)
        
        # Run scan in separate thread to keep GUI responsive
        thread = threading.Thread(target=self.run_scan_process, args=(path,))
        thread.start()

    def run_scan_process(self, path):
        try:
            self.update_status("Escaneando arquivos...", 10)
            files = scan_images(path)
            
            if not files:
                self.root.after(0, lambda: self.finish_scan("Nenhuma imagem encontrada."))
                return

            self.update_status("Gerando hashes...", 30)
            hash_map = {}
            total = len(files)
            
            for i, file in enumerate(files):
                h = calculate_phash(file)
                if h:
                    hash_map[file] = h
                
                # Update progress every 10 files to avoid overhead
                if i % 10 == 0:
                    progress_val = 30 + (i / total * 50)
                    self.root.after(0, lambda v=progress_val: self.progress.configure(value=v))

            self.update_status("Comparando similaridades...", 80)
            
            # Calculate Hamming distance threshold from percentage
            percent = self.similarity_percent.get()
            from comparator import percent_to_threshold
            threshold = percent_to_threshold(percent)
            
            self.duplicates = find_duplicates(hash_map, threshold=threshold)
            
            self.root.after(0, self.display_results)
            self.root.after(0, lambda: self.finish_scan(f"Concluído! {len(self.duplicates)} grupos encontrados."))

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Erro", str(e)))
            self.root.after(0, lambda: self.scan_btn.config(state=tk.NORMAL))

    def update_status(self, text, progress_val):
        self.root.after(0, lambda: self.status_label.config(text=text))
        self.root.after(0, lambda: self.progress.configure(value=progress_val))

    def display_results(self):
        if not self.duplicates:
            self.result_list.insert(tk.END, "Nenhuma duplicada encontrada.")
            return

        for main_img, group in self.duplicates.items():
            self.result_list.insert(tk.END, f"--- Grupo de Similaridade ---")
            # List all images in the group, including the main one
            for img in group:
                self.result_list.insert(tk.END, f"  - {img}")
            self.result_list.insert(tk.END, "")

    def update_preview(self, event):
        selection = self.result_list.curselection()
        if not selection:
            return

        idx = selection[0]
        text = self.result_list.get(idx)

        if text.startswith("  - "):
            path = text[4:].strip()
            try:
                img = Image.open(path)
                # Resize image to fit in preview area while keeping aspect ratio
                img.thumbnail((300, 300))
                photo = ImageTk.PhotoImage(img)
                self.preview_label.config(image=photo, text="")
                self.preview_label.image = photo  # Keep a reference
            except Exception as e:
                self.preview_label.config(image='', text=f"Erro ao carregar:\n{e}")
        else:
            self.preview_label.config(image='', text="Selecione uma imagem")

    def finish_scan(self, message):
        self.status_label.config(text=message)
        self.progress.configure(value=100)
        self.scan_btn.config(state=tk.NORMAL)

    def delete_selected(self):
        selected_indices = self.result_list.curselection()
        if not selected_indices:
            return
            
        if messagebox.askyesno("Confirmar", "Deseja deletar permanentemente os arquivos selecionados?"):
            for idx in reversed(selected_indices):
                text = self.result_list.get(idx)
                if text.startswith("  - "):
                    path = text[4:].strip()
                    try:
                        os.remove(path)
                        self.result_list.delete(idx)
                    except Exception as e:
                        print(f"Erro ao deletar {path}: {e}")
            messagebox.showinfo("Sucesso", "Arquivos deletados.")

    def move_to_backup(self):
        selected_indices = self.result_list.curselection()
        if not selected_indices:
            return

        path_root = self.selected_path.get()
        if not path_root:
            messagebox.showwarning("Aviso", "Selecione a pasta de origem primeiro.")
            return

        try:
            with open('config.json', 'r') as f:
                config = json.load(f)
            
            backup_dir = os.path.join(path_root, config['default_move_folder'])
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)

            files_moved = 0
            for idx in reversed(selected_indices):
                text = self.result_list.get(idx)
                if text.startswith("  - "):
                    path = text[4:].strip()
                    try:
                        shutil.move(path, os.path.join(backup_dir, os.path.basename(path)))
                        self.result_list.delete(idx)
                        files_moved += 1
                    except Exception as e:
                        print(f"Erro ao mover {path}: {e}")
            
            if files_moved > 0:
                messagebox.showinfo("Sucesso", f"{files_moved} arquivos movidos para {backup_dir}")
            else:
                messagebox.showwarning("Aviso", "Nenhum arquivo válido para mover foi selecionado.")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao processar backup: {e}")
