import tkinter as tk
from tkinter import ttk

def run_test():
    root = tk.Tk()
    root.title("Teste Tkinter")
    root.geometry("300x200")
    
    label = ttk.Label(root, text="Se você vê esta janela, o Tkinter está funcionando!")
    label.pack(pady=20)
    
    button = ttk.Button(root, text="Fechar", command=root.destroy)
    button.pack(pady=10)
    
    root.mainloop()

if __name__ == "__main__":
    run_test()