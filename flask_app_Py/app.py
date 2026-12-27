import os
from random import choice, randint

from flask import Flask, redirect, render_template, request, session, url_for


def create_app():
    """Create the Flask application and register the game route."""
    app = Flask(__name__)
    # Flask signs session cookies with this key. A random key resets games on restart.
    app.secret_key = os.getenv('SECRET_KEY') or os.urandom(32)

    @app.route('/', methods=['GET', 'POST'])
    def home():
        """Show the current board on GET and process a button click on POST."""
        guess = request.form.get('guess')
        # A new game starts with one visible card and no win or loss yet.
        if 'cards' not in session or guess == 'restart':
            session['cards'] = [randint(2, 16)]
            session['result'] = ''

        cards = session['cards']
        # Once the game ends, only the restart button can change the board.
        if not session['result'] and guess in ('higher', 'lower'):
            last = cards[-1]
            # Exclude the previous value so every draw is strictly higher or lower.
            card = choice([n for n in range(2, 17) if n != last])
            # Reassign the list so Flask detects the session change.
            session['cards'] = cards + [card]
            # Check for a wrong guess first, even on the tenth card.
            if (card > last) != (guess == 'higher'):
                session['result'] = 'Game over!'
            elif len(session['cards']) == 10:
                session['result'] = 'You win!'

        # Redirect after each click so refreshing the page won't repeat the guess.
        if request.method == 'POST':
            return redirect(url_for('home'))

        return render_template('index.html', title='Higher or Lower',
                               cards=cards, result=session['result'])

    return app


# Start the development server only when running this file directly.
if __name__ == '__main__':
    create_app().run(debug=True)
