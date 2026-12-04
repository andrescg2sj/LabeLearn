


# Database Structure

The database is stored in the filesystem, in a given path.

By default, the server user `./data/` relative to the execution path.

A database must contain:

- `labelusers.json`.
- `users/` subfolder. There will be a `.json` file for each user
- `forms/` subfolder.
- `labels/`. A subfolder will be created for each user, and her or his labels will be stored ther.

The `data/` folder also contains:

- `exercises/`. It contains the exercises to be annotated.
- `test/`. Contains miscelaneous files for testing purposes.

