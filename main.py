import sys
import json
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QGridLayout,QLineEdit, QPushButton, QTextEdit, QMessageBox, QListWidget, QListWidgetItem, QListView)
from PyQt5.QtCore import Qt , QStringListModel 
from PyQt5.QtGui import QFont,QClipboard 
from mega import Mega
class copy_botton(QPushButton):
    def __init__(self, namex):
        super().__init__()
        self.namex = namex
        self.clicked.connect(self.copy_selection_data)
    def copy_selection_data(self):  
        clipboard = QApplication.clipboard()
        clipboard.setText(self.namex)
        
class MegaDownloader(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('MEGA JSON Explorer')
        self.setGeometry(300, 300, 400, 500)
        
        layout = QVBoxLayout()

        # --- Campo: Correo ---
        self.input_email = QLineEdit()
        self.input_email.setText("sorrinoka@gmail.com")       
        layout.addWidget(self.input_email)
        
        # Layout horizontal para la contraseña y el botón de ojo
        self.pass_layout = QHBoxLayout()
        
        self.input_pass = QLineEdit()
        self.input_pass.setEchoMode(QLineEdit.Password) # Por defecto oculto
        self.input_pass.setText("contraseñamega")       
        self.pass_layout.addWidget(self.input_pass)

        self.btn_toggle = QPushButton('👁') # Podrías usar un ícono o texto
        self.btn_toggle.setFixedWidth(40)
        self.btn_toggle.setCheckable(True)
        self.btn_toggle.toggled.connect(self.toggle_password_visibility)
        self.pass_layout.addWidget(self.btn_toggle)
        
        layout.addLayout(self.pass_layout)

        # --- Botón de acción ---
        self.btn_descargar = QPushButton('Conectar y Analizar')
        self.btn_descargar.clicked.connect(self.procesar_mega)
        self.btn_descargar.setStyleSheet("background-color: #d9534f; color: white; padding: 10px;")
        layout.addWidget(self.btn_descargar)

        # --- Salida ---
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        layout.addWidget(self.output_text)
           
        self.lista_items = QListView()
        modelo = QStringListModel(["tex", "pou", "pjk","ujl"])       
        self.lista_items.setModel(modelo)       
        layout.addWidget(self.lista_items)           
        self.lista_items.hide()       
        self.setLayout(layout)

    def toggle_password_visibility(self, checked):
        """ Cambia entre modo Password y modo Normal """
        if checked:
            self.input_pass.setEchoMode(QLineEdit.Normal)
            self.btn_toggle.setText('🔒') # Ícono cuando se muestra
        else:
            self.input_pass.setEchoMode(QLineEdit.Password)
            self.btn_toggle.setText('👁') # Ícono cuando se oculta
    def mode_items_select(self):
        self.btn_view = QPushButton("View") 
        self.btn_remove = QPushButton("Remove") 
        self.pass_layout.addWidget(self.btn_remove)
        self.pass_layout.addWidget(self.btn_view)
                 
        self.btn_view.clicked.connect(self.view_data_item)
    def view_data_item(self):        
        indexes = self.lista_items.selectionModel().selectedIndexes()
        if indexes : 
            self.lista_items.hide()         
            self.btn_view.hide()
            self.btn_remove.hide()
            self.view_item_layout = QGridLayout()
            self.data_view_wigdet = {}
            list_keys = ["item", "link", "nombre","apellido","clave","email"]
            list_values = []
            idx = indexes[0]
            index = self.lista_items.model().data(idx , Qt.DisplayRole) 
            list_values.append(index)
            idx = 0
            for key in self.data.keys():
                if key == index :
                    po = self.data[key]
                    for i in po : 
                        sd =i.keys()
                        for x in sd:
                            list_values.append(i[x])
                    break
                            
            for i in list_keys:
                if idx == 4:
                    clave = list_values[idx]
                    oculto = "*"*len(clave)
                    label_item = QLabel(oculto)
                else :
                    label_item = QLabel(list_values[idx])
                self.view_item_layout.addWidget(QLabel(f"{i} :"),idx,0)
                btn_item = copy_botton(list_values[idx])
                btn_item.setFixedWidth(20)
                self.view_item_layout.addWidget(label_item,idx,1)
                self.view_item_layout.addWidget(btn_item,idx,2)
                self.data_view_wigdet[i] = [label_item,btn_item]         
                idx = idx + 1
            
            self.pass_layout.addLayout(self.view_item_layout)
        else :
            QMessageBox.information(self, "Seleccion", "falta seleccionar")

    def procesar_mega(self):
        # ... (mismo código de lógica de MEGA que antes)
        email = self.input_email.text()
        password = self.input_pass.text()
        
        if not email or not password:
            QMessageBox.warning(self, 'Error', 'Faltan credenciales')
            return

        self.output_text.append("Iniciando sesión...")
        QApplication.processEvents()
        try:
            mega = Mega()
            # Intento de login
            m = mega.login(email, password)
            self.output_text.append("✅ Sesión iniciada correctamente.")
            
            # Búsqueda automática de dataOnline.json
            self.output_text.append("🔍 Buscando 'dataOnline.json'...")
            QApplication.processEvents()
            
            archivo = m.find('dataOnline.json')

            if archivo:
                self.output_text.append("📥 Archivo encontrado. Descargando contenido...")
                QApplication.processEvents()
                
                # Descarga temporal
                ruta_descargada = m.download(archivo)
                # Leer y parsear JSON
                with open(ruta_descargada, "r", encoding="utf-8") as f:
                    try:
                        self.data = json.load(f)
                        lista_keys= []
                        if isinstance(self.data, dict):
                            for key in self.data.keys():
                                lista_keys.append(f"{key}")
                            
                            modelo = QStringListModel(lista_keys)       
                            self.lista_items.setModel(modelo)       
                            self.output_text.hide()
                            self.lista_items.show()
                            self.btn_toggle.hide() 
                            self.btn_descargar.hide()
                            self.input_pass.hide()
                            self.input_email.hide()
                            self.mode_items_select()
                        else:
                            self.output_text.append("⚠️ El archivo no es un objeto JSON válido (diccionario).")
                            
                    except json.JSONDecodeError:
                        self.output_text.append("❌ Error: El archivo no tiene un formato JSON válido.")

                # Limpieza
                if os.path.exists(ruta_descargada):
                    os.remove(ruta_descargada)
            else:
                self.output_text.append("⚠️ No se encontró 'dataOnline.json' en la raíz de MEGA.")       # (Lógica de MEGA omitida aquí por brevedad, es la misma del paso anterior)
        except Exception as e:
            error_msg = str(e)
            if "Error 1" in error_msg:
                self.output_text.append("❌ Error 1: Credenciales incorrectas o fallo en la API.")
            else:
                self.output_text.append(f"❌ Error crítico: {error_msg}")               

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setFont(QFont("Arial", 18))   
    ex = MegaDownloader()
    ex.show()
    sys.exit(app.exec_())
