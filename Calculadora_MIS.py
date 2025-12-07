import tkinter as tk  
from tkinter import ttk, messagebox, scrolledtext, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import networkx as nx

def mis_backtracking(graph):
    """
    Obtiene TODOS los Conjuntos Máximos Independientes (MIS)
    usando Backtracking con poda.
    """
    mejores_solutions = []   # aquí guardaremos TODOS los MIS
    best_size = 0            # tamaño del MIS más grande hallado
    vertices = list(graph.keys())

    def grado_en_subgrafo(v, disponibles): # cuenta todos los vecinos que aun estan disponibles para la seleccion
        """Grado de v considerando solo vértices disponibles"""
        return len([n for n in graph[v] if n in disponibles])

    def backtrack(actual, disponibles_set):
        nonlocal mejores_solutions, best_size #permite modificar las variables externas

        # PODA: Si es posible superar el mejor encontrado, paro
        if len(actual) + len(disponibles_set) < best_size:
            return

        # CASO BASE Si ya no hay vértices disponibles
        if not disponibles_set:
            if len(actual) > best_size:
                best_size = len(actual)
                mejores_solutions = [actual.copy()] # Nuevo mejor, reincia la lista
            elif len(actual) == best_size:
                mejores_solutions.append(actual.copy()) # Igual de bueno, agrega
            return

        # Elegir vértice con menor grado
        # De todos los V disponibles, selecciona el que tenga (-) vecinos entre los V que aún están disponibles
        disponibles_list = list(disponibles_set)
        v = min(disponibles_list, key=lambda x: grado_en_subgrafo(x, disponibles_set))

        # Caso 1 — Incluir v
        nuevos_disponibles = disponibles_set - {v} - set(graph[v])
        backtrack(actual | {v}, nuevos_disponibles)

        # Caso 2 — Excluir v
        backtrack(actual, disponibles_set - {v})

    # Ejecutar
    backtrack(set(), set(vertices))
    return mejores_solutions


class MISVisualizer:   # Aqui tenemos la interfaz grafica
    def __init__(self, root):
        self.root = root # Vntana principal de tkinter
        self.root.title("Calculadora de Conjunto Máximo Independiente")
        self.root.geometry("1200x800")
        
        self.graph = None      # diccionario que representa el  grafo
        self.mis_list = None  # ahora guardamos todos los MIS
        self.mis = None       # este será el que se dibuje y es el primer MIS
        self.fig = None
        self.canvas = None
        self.export_btn = None  #  botón de exportar
        
        self.setup_ui() # Organización de la interfaz en 3 secciones principales
        
    def setup_ui(self):   #
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        title_label = ttk.Label(main_frame, text="Calculadora de Conjunto Máximo Independiente (MIS)", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Frame para entrada
        input_frame = ttk.LabelFrame(main_frame, text="Matriz de Adyacencia", padding="10")
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        instructions = """Ingrese la matriz de adyacencia en formato:
nodo: lista_de_vecinos

Ejemplo:
1: 2,5,6
2: 1,3,5
3: 2,4
4: 3
5: 1,2
6: 1"""
        
        instruction_label = ttk.Label(input_frame, text=instructions, justify=tk.LEFT)
        instruction_label.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        self.text_area = scrolledtext.ScrolledText(input_frame, width=30, height=20)     # ÁREA DONDE VAMOS A INGRESAR LA MATRIZ
        self.text_area.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        input_frame.columnconfigure(0, weight=1)
        input_frame.rowconfigure(1, weight=1)
        
        control_frame = ttk.Frame(input_frame)
        control_frame.grid(row=2, column=0, pady=(10, 0), sticky=(tk.W, tk.E))
        
        self.calculate_btn = ttk.Button(control_frame, text="Calcular MIS", command=self.calculate_mis)
        self.calculate_btn.grid(row=0, column=0, padx=(0, 10))
        
        self.clear_btn = ttk.Button(control_frame, text="Limpiar", command=self.clear_text)
        self.clear_btn.grid(row=0, column=1)
        
        # Visualización de matplotlib a tkinter
        viz_frame = ttk.LabelFrame(main_frame, text="Visualización del Grafo", padding="10")
        viz_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        viz_frame.columnconfigure(0, weight=1)
        viz_frame.rowconfigure(0, weight=1)
        
        self.fig = plt.Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=viz_frame)   # INGRESAMOS LA PARTE DE VISUALIZACIÓN A TKINtER
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Resultados
        result_frame = ttk.LabelFrame(main_frame, text="Resultados", padding="10")
        result_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))

        # Caja de texto desplazable para MIS
        self.mis_textbox = scrolledtext.ScrolledText(result_frame, width=200, height=2, wrap=tk.NONE)
        self.mis_textbox.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E))
        self.mis_textbox.configure(font=("Arial", 10))

        self.size_label = ttk.Label(result_frame, text="Tamaño: ", font=("Arial", 10))  # mostramos el tamaño del MIS
        self.size_label.grid(row=1, column=0, sticky=tk.W)

        self.total_label = ttk.Label(result_frame, text="Total de MIS: ", font=("Arial", 10))
        self.total_label.grid(row=2, column=0, sticky=tk.W)

        # BOTÓN DE EXPORTAR cuando generamos el MIS
        self.export_btn = ttk.Button(result_frame, text="Exportar a TXT", command=self.export_to_txt)
        self.export_btn.grid(row=1, column=1, padx=10)
        self.export_btn.grid_remove()  # ocultar hasta que se calcule un MIS

        # Leyenda movida abajo
        legend_frame = ttk.Frame(result_frame)
        legend_frame.grid(row=3, column=0, columnspan=3, sticky=tk.W, pady=(10, 0))

        ttk.Label(legend_frame, text="Leyenda:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W)
        ttk.Label(legend_frame, text=" Nodos en MIS", foreground="red").grid(row=1, column=0, sticky=tk.W)
        ttk.Label(legend_frame, text=" Nodos fuera del MIS", foreground="blue").grid(row=2, column=0, sticky=tk.W)
    
    def clear_text(self):
        self.text_area.delete(1.0, tk.END)
    
    def parse_graph(self, text):   # Convertimos el texto en un diccionario de adyacencia
        graph = {}
        lines = text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or ':' not in line:
                continue
                
            node, neighbors_str = line.split(':', 1)
            node = node.strip()
            neighbors = [n.strip() for n in neighbors_str.split(',') if n.strip()]
            graph[node] = neighbors
        
        return graph
    
    def calculate_mis(self): # Todo el proceso desde que se obtiene la instancia hasta que llama visualize_graph() para visualizar
        try:
            text = self.text_area.get(1.0, tk.END)
            self.graph = self.parse_graph(text)
            
            if not self.graph:
                messagebox.showerror("Error", "El grafo está vacío o tiene formato incorrecto")
                return
            
            # Obtener TODOS los MIS
            self.mis_list = mis_backtracking(self.graph)

            # Mostrar el primero en el grafo
            self.mis = self.mis_list[0]

            # Mostrar todos en texto
            mis_text = ",   ".join(str(sorted(mis)) for mis in self.mis_list)

            self.mis_textbox.configure(state="normal")
            self.mis_textbox.delete(1.0, tk.END)
            self.mis_textbox.insert(tk.END, mis_text)
            self.mis_textbox.configure(state="disabled")

            self.size_label.config(text=f"Tamaño: {len(self.mis)}")
            self.total_label.config(text=f"Total de MIS: {len(self.mis_list)}")
            
            # Mostrar BOTÓN de exportar
            self.export_btn.grid()

            self.visualize_graph()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar el grafo: {str(e)}")
    
    def export_to_txt(self):
        """Exporta todos los MIS a un archivo de texto elegido por el usuario."""
        if not self.mis_list:
            messagebox.showerror("Error", "Primero calcule un MIS.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivo de texto", "*.txt")],
            title="Guardar MIS como TXT"
        )

        if not filepath:
            return

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("LISTA DE TODOS LOS MIS ENCONTRADOS\n")
                f.write("------------------------------------\n\n")

                for i, mis in enumerate(self.mis_list, start=1):
                    f.write(f"MIS #{i}: {sorted(mis)}\n")

            messagebox.showinfo("Éxito", "Archivo guardado correctamente.")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo: {str(e)}")

    def visualize_graph(self): 
        if self.graph is None or self.mis is None:
            return
        
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        
        G = nx.Graph()  # Se dibuja el grafo con networkx
        
        for node, neighbors in self.graph.items():
            G.add_node(node)
            for neighbor in neighbors:
                if neighbor in self.graph:
                    G.add_edge(node, neighbor)
        
        pos = nx.spring_layout(G, k=1, iterations=50)
        
        node_colors = []
        for node in G.nodes():
            if node in self.mis:
                node_colors.append('red')
            else:
                node_colors.append('lightblue')
        
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=500, alpha=0.9, ax=ax)
        nx.draw_networkx_edges(G, pos, alpha=0.5, ax=ax)
        nx.draw_networkx_labels(G, pos, font_size=10, font_weight='bold', ax=ax)
        
        ax.set_title(f"MIS (Tamaño: {len(self.mis)})", fontsize=14, pad=20)
        ax.axis('off')
        
        self.fig.tight_layout()
        self.canvas.draw()
    
    def run(self):
        self.root.mainloop()

def main():
    root = tk.Tk()  # Cración de ventana principal
    app = MISVisualizer(root) # Instancia la aplicación
    app.run() # Instancia los eventos

if __name__ == "__main__":
    main() # punto de entrada del programa
