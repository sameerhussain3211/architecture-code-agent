import tkinter as tk

from gui.app import CodingAgentApp


def main():

    root = tk.Tk()

    app = CodingAgentApp(root)

    root.mainloop()


if __name__ == "__main__":

    main()