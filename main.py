from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QScrollArea, QFrame, QTabWidget, QMessageBox
)

# modules for GUI and API usage
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt
import sys
import requests

# import every function from database.py
from database import (
    create_tables, insert_movie, move_to_watched,
    update_favorite, delete_from_watchlist,
    get_movies_by_status, get_favorites, delete_by_title_and_status
)

API_KEY = "10ceba9d"

class MovieApp(QWidget):
    def __init__(self): # set up window, theme, tabs and load data
        super().__init__() # initializes base QWidget
        self.setWindowTitle("Movie App") # App name
        self.setStyleSheet("background-color: #301934; color: white;") # bg, fg
        self.setMinimumSize(800, 600) # minimum window size
        self.current_result = None # stores latest API result

        # wrap the entire window content
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(main_layout)

        self.tabs = QTabWidget() # container for the 4 tabs
        # style the tabs
        self.tabs.setStyleSheet("""
            QTabBar::tab {
                background: #512da8;
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
                margin-right: 4px;
            }
            QTabBar::tab:selected {
                background: #7e57c2;
            }
            QTabWidget::pane {
                border-top: 3px solid #9575cd;
                background: #301934;
                margin-top: 10px;
            }
        """)

        # define tab placeholders
        self.search_tab = QWidget()
        self.watched_tab = QWidget()
        self.watchlist_tab = QWidget()
        self.favorites_tab = QWidget()

        # attach each tab to the tab panel        
        self.tabs.addTab(self.search_tab, "Search")
        self.tabs.addTab(self.watched_tab, "Watched")
        self.tabs.addTab(self.watchlist_tab, "Watchlist")
        self.tabs.addTab(self.favorites_tab, "Favorites")

        main_layout.addWidget(self.tabs) # put the tab panel on the window

        self.init_search_tab() # set up the search tab content
        self.refresh_tabs() # fill the other tabs with saved movies

    def init_search_tab(self): # layout for the search tab
        layout = QVBoxLayout(self.search_tab)

        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search movie/show...")
        self.search_input.setStyleSheet("padding: 6px; border-radius: 8px;")

        self.search_button = QPushButton("Search")
        self.search_button.clicked.connect(self.search_movie)
        self.search_button.setStyleSheet("padding: 6px; border-radius: 8px; background-color: #512da8; color: white;")

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_button)
        layout.addLayout(search_layout)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_widget = QFrame()
        self.scroll_layout = QVBoxLayout(self.scroll_widget)
        self.scroll_area.setWidget(self.scroll_widget)
        layout.addWidget(self.scroll_area)

        self.poster = QLabel()
        self.poster.setFixedSize(250, 350)
        self.poster.setStyleSheet("background-color: transparent;")
        self.poster.setAlignment(Qt.AlignCenter)

        self.details = QLabel("Details will appear here.")
        self.details.setWordWrap(True)
        self.details.setStyleSheet("padding-left: 10px; font-size: 14pt;")

        self.result_layout = QHBoxLayout()
        self.result_layout.setContentsMargins(0, 10, 0, 10)
        self.result_layout.addWidget(self.poster)
        self.result_layout.addWidget(self.details)
        self.scroll_layout.addLayout(self.result_layout)

        self.button_layout = QHBoxLayout()
        self.watchlist_button = QPushButton("Save to Watchlist")
        self.watchlist_button.setStyleSheet("padding: 6px; border-radius: 12px; background-color: #7e57c2; color: white;")
        self.watchlist_button.clicked.connect(self.save_to_watchlist)

        self.watched_button = QPushButton("Mark as Watched")
        self.watched_button.setStyleSheet("padding: 6px; border-radius: 12px; background-color: #7e57c2; color: white;")
        self.watched_button.clicked.connect(self.mark_as_watched)

        self.favorite_button = QPushButton("Favorite")
        self.favorite_button.setStyleSheet("padding: 6px; border-radius: 12px; background-color: #7e57c2; color: white;")
        self.favorite_button.clicked.connect(self.mark_as_favorite)

        for btn in [self.watchlist_button, self.watched_button, self.favorite_button]:
            btn.setVisible(False)
            self.button_layout.addWidget(btn)

        self.scroll_layout.addLayout(self.button_layout)

    def init_list_tab(self, tab, status): # dynamic tab builder — loops through matching DB rows and shows them as cards
        if not tab.layout():
            tab.setLayout(QVBoxLayout())

        layout = tab.layout()

        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        # Create scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        frame = QFrame()
        inner_layout = QVBoxLayout(frame)

        # Get data
        movies = get_favorites() if status == "favorite" else get_movies_by_status(status)

        # for each movie, make a card
        for row in movies:
            _, imdb_id, title, year, media_type, genre, rating, plot, poster_url, stat, fav = row

            card = QFrame()
            card.setStyleSheet("background-color: #512da8; border-radius: 8px; margin: 10px;")
            card_layout = QHBoxLayout(card)

            poster = QLabel()
            poster.setFixedSize(100, 150)
            if poster_url and poster_url != "N/A":
                try:
                    img_data = requests.get(poster_url).content
                    pix = QPixmap()
                    pix.loadFromData(img_data)
                    poster.setPixmap(pix.scaled(100, 150, Qt.KeepAspectRatio))
                except:
                    poster.setText("No Image")
            else:
                poster.setText("No Image")
            poster.setStyleSheet("background-color: transparent;")
            poster.setAlignment(Qt.AlignCenter)

            info = QLabel(f"<b>{title}</b> ({year})<br><b>Type:</b> {media_type}<br>"
                          f"<b>Genre:</b> {genre}<br><b>Rating:</b> {rating}<br><br>{plot}")
            info.setWordWrap(True)
            info.setStyleSheet("font-size: 10pt; padding-left: 10px;")

            right_box = QVBoxLayout()
            right_box.addWidget(info)

            action_btn = QPushButton()
            action_btn.setStyleSheet("padding: 4px; border-radius: 10px; background-color: #9575cd; color: white;")

            if status == "watchlist":
                action_btn.setText("Mark as Watched")
                action_btn.clicked.connect(lambda _, t=title: self.mark_watched_from_list(t))
                remove_btn = QPushButton("Remove from Watchlist")
                remove_btn.setStyleSheet("padding: 4px; border-radius: 10px; background-color: #d32f2f; color: white;")
                remove_btn.clicked.connect(lambda _, t=title: self.remove_from_watchlist(t))
                right_box.addWidget(remove_btn) 
            elif status == "watched":
                action_btn.setText("Favorite")
                action_btn.clicked.connect(lambda _, t=title: self.mark_fav_from_list(t))
                remove_btn = QPushButton("Remove from Watched")
                remove_btn.setStyleSheet("padding: 4px; border-radius: 10px; background-color: #d32f2f; color: white;")
                remove_btn.clicked.connect(lambda _, t=title: self.remove_from_watched(t))
                right_box.addWidget(remove_btn)
            elif status == "favorite":
                action_btn.setText("Unfavorite")
                action_btn.clicked.connect(lambda _, t=title: self.unfav_from_list(t))

            right_box.addWidget(action_btn)
            card_layout.addWidget(poster)
            card_layout.addLayout(right_box)
            inner_layout.addWidget(card)

        scroll.setWidget(frame)
        layout.addWidget(scroll)

    def refresh_tabs(self): # clears and re-renders Watchlist, Watched, and Favorites
        self.init_list_tab(self.watchlist_tab, "watchlist")
        self.init_list_tab(self.watched_tab, "watched")
        self.init_list_tab(self.favorites_tab, "favorite")

    def search_movie(self): # get movie details from OMDB API.
        query = self.search_input.text().strip()
        if not query:
            return

        url = f"http://www.omdbapi.com/?apikey={API_KEY}&t={query}"
        try:
            response = requests.get(url)
            data = response.json()

            if data.get("Response") == "True":
                self.current_result = data
                self.details.setText(
                    f"<b>{data['Title']}</b> ({data['Year']})<br>"
                    f"<b>Type:</b> {data['Type'].capitalize()}<br>"
                    f"<b>Genre:</b> {data['Genre']}<br>"
                    f"<b>Rating:</b> {data['imdbRating']}<br><br>"
                    f"{data['Plot']}"
                )

                poster_url = data.get("Poster")
                if poster_url and poster_url != "N/A":
                    img_data = requests.get(poster_url).content
                    pixmap = QPixmap()
                    pixmap.loadFromData(img_data)
                    self.poster.setPixmap(pixmap.scaled(250, 350, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                else:
                    self.poster.clear()
                    self.poster.setText("No Image")

                for btn in [self.watchlist_button, self.watched_button, self.favorite_button]:
                    btn.setVisible(True)
            else:
                self.details.setText("Movie not found.")
                self.poster.setText("No Image")
                for btn in [self.watchlist_button, self.watched_button, self.favorite_button]:
                    btn.setVisible(False)

        except Exception as e:
            self.details.setText(f"Error: {str(e)}")

    # actions for the movie searched
    def save_to_watchlist(self):
        if self.current_result:
            insert_movie(self.current_result, "watchlist")
            QMessageBox.information(self, "Saved", "Added to Watchlist")
            self.refresh_tabs()

    def mark_as_watched(self):
        if self.current_result:
            insert_movie(self.current_result, "watched")
            QMessageBox.information(self, "Saved", "Marked as Watched")
            self.refresh_tabs()

    def mark_as_favorite(self):
        if self.current_result:
            insert_movie(self.current_result, "watched")
            update_favorite(self.current_result["Title"], 1)
            QMessageBox.information(self, "Saved", "Marked as Favorite")
            self.refresh_tabs()

    # actions for the movies already saved
    def mark_watched_from_list(self, title):
        move_to_watched(title)
        QMessageBox.information(self, "Updated", f"'{title}' moved to Watched")
        self.refresh_tabs()

    def mark_fav_from_list(self, title):
        update_favorite(title, 1)
        QMessageBox.information(self, "Updated", f"'{title}' added to Favorites")
        self.refresh_tabs()

    def unfav_from_list(self, title):
        update_favorite(title, 0)
        QMessageBox.information(self, "Updated", f"'{title}' removed from Favorites")
        self.refresh_tabs()

    def remove_from_watchlist(self, title):
        delete_by_title_and_status(title, "watchlist")
        QMessageBox.information(self, "Removed", f"'{title}' removed from Watchlist")
        self.refresh_tabs()
    
    def remove_from_watched(self, title):
        delete_by_title_and_status(title, "watched")
        QMessageBox.information(self, "Removed", f"'{title}' removed from Watched list")
        self.refresh_tabs()

if __name__ == "__main__":
    create_tables()
    app = QApplication(sys.argv)
    window = MovieApp()
    window.show()
    sys.exit(app.exec())
