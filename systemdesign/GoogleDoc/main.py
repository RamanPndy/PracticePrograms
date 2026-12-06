from abc import ABC, abstractmethod

class DocumentElement(ABC):
    def render(self):
        pass

class TextElement(DocumentElement):
    def __init__(self, text):
        super().__init__()
        self.text = text

    def render(self):
        super().render()
        return self.text

class ImageElement(DocumentElement):
    def __init__(self, imagePath):
        super().__init__()
        self.imagePath = imagePath

    def render(self):
        super().render()
        return self.imagePath

class Persistence(ABC):
    def save(self,fileContent, fileName):
        pass

class FileSave(Persistence):
    def save(self, fileContent, fileName):
        super().save(fileContent, fileName)
        with open(fileName, "w") as f:
            f.write(fileContent)
        print ("File is saved")

class DBSave(Persistence):
    def save(self, fileContent, fileName):
        super().save(fileContent, fileName)
        print("file content is saved to DB")

class Document:
    def __init__(self):
        self.elements = []

    def addElement(self, de):
        self.elements.append(de)

    def render(self):
        for de in self.elements:
            de.render()

class DocumentEditor:
    def __init__(self):
        self.doc = Document()
        self.db = Persistence()

    def addText(self,text):
        te = TextElement(text)
        self.doc.addElement(te)

    def addImage(self, imagePath):
        ie = ImageElement(imagePath)
        self.doc.addElement(ie)


