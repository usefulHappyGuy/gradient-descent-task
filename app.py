import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class DataAnalysisApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("TestingSuiteApp - Panel Analityczny")
        self.geometry("1150x650")
        self.configure(bg="#f0f0f0")
        
        self.dane_wejsciowe = None
        self.wspolczynnik_a = None
        self.wspolczynnik_b = None
        self.typ_skali = tk.StringVar(value="linear")
        
        self.inicjalizuj_interfejs()
        
    def inicjalizuj_interfejs(self):
        glowny_kontener = ttk.Frame(self, padding=15)
        glowny_kontener.grid(row=0, column=0, sticky="nsew")
        
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        
        glowny_kontener.columnconfigure(0, weight=1)  
        glowny_kontener.columnconfigure(1, weight=2)  
        glowny_kontener.columnconfigure(2, weight=4)  
        glowny_kontener.rowconfigure(0, weight=1)

        # ---------------------------------------------------------
        # 1. BOCZNY PANEL STEROWANIA
        # ---------------------------------------------------------
        panel_opcji = ttk.LabelFrame(glowny_kontener, text=" Opcje i Narzędzia ", padding=10)
        panel_opcji.grid(row=0, column=0, sticky="nws", padx=5)
        
        przycisk_wczytaj = ttk.Button(panel_opcji, text="Otwórz plik CSV", command=self.proces_wczytywania_csv)
        # NAPRAWIONE: Używamy sticky="ew" zamiast fill=tk.X
        przycisk_wczytaj.grid(row=0, column=0, sticky="ew", pady=8)
        
        ramka_ustawien = ttk.LabelFrame(panel_opcji, text=" Konfiguracja osi Y ", padding=5)
        ramka_ustawien.grid(row=1, column=0, sticky="ew", pady=8)
        
        skala_liniowa = ttk.Radiobutton(ramka_ustawien, text="Skala standardowa", variable=self.typ_skali, value="linear", command=self.odswiez_widok_wykresu)
        skala_liniowa.grid(row=0, column=0, sticky="w", pady=2)
        skala_log = ttk.Radiobutton(ramka_ustawien, text="Skala logarytmiczna", variable=self.typ_skali, value="log", command=self.odswiez_widok_wykresu)
        skala_log.grid(row=1, column=0, sticky="w", pady=2)
        
        przycisk_regresja = ttk.Button(panel_opcji, text="Uruchom model regresji", command=self.algorytm_regresji)
        przycisk_regresja.grid(row=2, column=0, sticky="ew", pady=8)
        
        self.ramka_estymatow = ttk.LabelFrame(panel_opcji, text=" Parametry prostej ", padding=8)
        self.ramka_estymatow.grid(row=3, column=0, sticky="ew", pady=10)
        
        self.tekst_a = ttk.Label(self.ramka_estymatow, text="a (nachylenie): ---")
        self.tekst_a.grid(row=0, column=0, sticky="w", pady=3)
        self.tekst_b = ttk.Label(self.ramka_estymatow, text="b (przecięcie): ---")
        self.tekst_b.grid(row=1, column=0, sticky="w", pady=3)

        # ---------------------------------------------------------
        # 2. SEKCJA TABELI DANYCH
        # ---------------------------------------------------------
        ramka_tabeli = ttk.LabelFrame(glowny_kontener, text=" Podgląd serii danych ", padding=5)
        ramka_tabeli.grid(row=0, column=1, sticky="nsew", padx=5)
        ramka_tabeli.columnconfigure(0, weight=1)
        ramka_tabeli.rowconfigure(0, weight=1)
        
        self.widok_tabeli = ttk.Treeview(ramka_tabeli, columns=("c1", "c2"), show="headings")
        self.widok_tabeli.heading("c1", text="Czas (time)")
        self.widok_tabeli.heading("c2", text="Wartość (value)")
        self.widok_tabeli.column("c1", width=95, anchor=tk.CENTER)
        self.widok_tabeli.column("c2", width=95, anchor=tk.CENTER)
        
        suwak_pionowy = ttk.Scrollbar(ramka_tabeli, orient=tk.VERTICAL, command=self.widok_tabeli.yview)
        self.widok_tabeli.configure(yscrollcommand=suwak_pionowy.set)
        
        self.widok_tabeli.grid(row=0, column=0, sticky="nsew")
        suwak_pionowy.grid(row=0, column=1, sticky="ns")

        # ---------------------------------------------------------
        # 3. SEKCJA WIZUALIZACJI
        # ---------------------------------------------------------
        ramka_wykresu = ttk.LabelFrame(glowny_kontener, text=" Wykres funkcji ", padding=5)
        ramka_wykresu.grid(row=0, column=2, sticky="nsew", padx=5)
        ramka_wykresu.columnconfigure(0, weight=1)
        ramka_wykresu.rowconfigure(0, weight=1)
        
        self.figura, self.obszar_wykresu = plt.subplots(figsize=(6, 5))
        self.plotno_graficzne = FigureCanvasTkAgg(self.figura, master=ramka_wykresu)
        self.plotno_graficzne.get_tk_widget().grid(row=0, column=0, sticky="nsew")

    def proces_wczytywania_csv(self):
        wybrany_plik = filedialog.askopenfilename(filetypes=[("Pliki CSV", "*.csv")])
        if not wybrany_plik:
            return
        
        try:
            self.dane_wejsciowe = pd.read_csv(wybrany_plik, sep=';')
            
            if 'time' not in self.dane_wejsciowe.columns or 'value' not in self.dane_wejsciowe.columns:
                raise KeyError("Brak wymaganych kolumn 'time' i 'value'.")
            
            for czysc_wiersz in self.widok_tabeli.get_children():
                self.widok_tabeli.delete(czysc_wiersz)
                
            for indeks, rekord in self.dane_wejsciowe.iterrows():
                self.widok_tabeli.insert("", tk.END, values=(f"{rekord['time']:.3f}", f"{rekord['value']:.3f}"))
            
            self.wspolczynnik_a = None
            self.wspolczynnik_b = None
            self.tekst_a.config(text="a (nachylenie): ---")
            self.tekst_b.config(text="b (przecięcie): ---")
            
            self.generuj_grafike()
            
        except Exception as blad:
            messagebox.showerror("Błąd struktury", f"Niepoprawny format pliku CSV:\n{str(blad)}")
            
    def algorytm_regresji(self):
        if self.dane_wejsciowe is None:
            messagebox.showwarning("Brak danych", "Wczytaj plik przed uruchomieniem obliczeń.")
            return
        
        osi_x = self.dane_wejsciowe['time'].values
        osi_y = self.dane_wejsciowe['value'].values
        
        self.wspolczynnik_a, self.wspolczynnik_b = np.polyfit(osi_x, osi_y, 1)
        
        self.tekst_a.config(text=f"a (nachylenie): {self.wspolczynnik_a:.4f}")
        self.tekst_b.config(text=f"b (przecięcie): {self.wspolczynnik_b:.4f}")
        
        self.generuj_grafike()
        
    def odswiez_widok_wykresu(self):
        if self.dane_wejsciowe is not None:
            self.generuj_grafike()
            
    def generuj_grafike(self):
        if self.dane_wejsciowe is None:
            return
            
        self.obszar_wykresu.clear()
        
        self.obszar_wykresu.scatter(
            self.dane_wejsciowe['time'], 
            self.dane_wejsciowe['value'], 
            color='#1f77b4', 
            label='Punkty pomiarowe', 
            s=20, 
            edgecolors='none', 
            alpha=0.75
        )
        
        if self.wspolczynnik_a is not None and self.wspolczynnik_b is not None:
            punkty_prostej = np.linspace(self.dane_wejsciowe['time'].min(), self.dane_wejsciowe['time'].max(), 100)
            wartosci_prostej = self.wspolczynnik_a * punkty_prostej + self.wspolczynnik_b
            self.obszar_wykresu.plot(
                punkty_prostej, 
                wartosci_prostej, 
                color='#d62728', 
                label=f'Dopasowanie: y={self.wspolczynnik_a:.2f}x+{self.wspolczynnik_b:.2f}', 
                linewidth=2.5
            )
            
        self.obszar_wykresu.set_xlabel('Oś czasu (time)', labelpad=8, fontsize=10)
        self.obszar_wykresu.set_ylabel('Oś wartości (value)', fontsize=10)
        self.obszar_wykresu.set_yscale(self.typ_skali.get())
        self.obszar_wykresu.grid(True, which="both", linestyle=":", alpha=0.6, color="gray")
        self.obszar_wykresu.legend(loc='upper left', frameon=True, facecolor='white', edgecolor='none')
        
        self.figura.tight_layout()
        self.plotno_graficzne.draw()

if __name__ == "__main__":
    app = DataAnalysisApp()
    app.mainloop()