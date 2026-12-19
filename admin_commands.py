import click

from flask.cli import with_appcontext
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import generate_password_hash

from models import db, User


def save_changes():
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise click.ClickException("Unable to save account changes")


@click.command("create-admin")
@click.argument("username")
@with_appcontext
def create_admin(username):
    if not username or len(username) > 80 or username != username.strip():
        raise click.ClickException("Invalid username")

    db.create_all()

    if User.query.filter_by(username=username).first():
        raise click.ClickException("Username already exists")

    password = click.prompt(
        "Password", hide_input=True, confirmation_prompt=True
    )

    if not 8 <= len(password) <= 256 or not password.strip():
        raise click.ClickException("Invalid password length")

    db.session.add(User(
        username=username,
        password=generate_password_hash(password),
        role="admin"
    ))

    save_changes()

    click.echo("Administrator created successfully")


@click.command("set-user-role")
@click.argument("username")
@click.argument("role", type=click.Choice(["pending", "reader", "admin"]))
@with_appcontext
def set_user_role(username, role):
    user = User.query.filter_by(username=username).first()

    if user is None:
        raise click.ClickException("User not found")

    user.role = role
    save_changes()

    click.echo("User role updated successfully")


def register_admin_commands(app):
    app.cli.add_command(create_admin)
    app.cli.add_command(set_user_role)
