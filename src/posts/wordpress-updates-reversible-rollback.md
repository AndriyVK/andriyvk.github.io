title: Make WordPress updates reversible: snapshot, health check, one-click rollback
description: A plugin update returned HTTP 500 on my test site. How a snapshot before the update, a check after it and a files-first rollback brought the site back, with real output.
date: 2026-12-28
lang: en
slug: wordpress-updates-reversible-rollback
pair: onovlennia-wordpress-z-vidkatom
---
You click "Update", WordPress says "Plugin updated successfully", and the home page answers with an error. An update is
reversible when three things are true: the old files are saved before it starts, someone checks the site after it, and
going back takes one step. This guide shows how to get all three with a free plugin from the WordPress directory:
[UndoUpdate](https://wordpress.org/plugins/undoupdate/).

> Disclosure: I built UndoUpdate. All features are free. The output below is from my test site on 28 December 2026:
> WordPress 7.2, UndoUpdate 0.1.7, and an invented plugin, Gallery Plus, whose new version I broke on purpose.

## The setup

Install UndoUpdate from **Plugins - Add Plugin** and activate it. The next update is already protected. The settings are
in **Tools - UndoUpdate**.

## Step 1. Snapshot before the update

Gallery Plus 3.0.2 works. I updated it to 3.1.0, and the home page started to return HTTP 500. The snapshot had been
taken before the first file was replaced:

```text
$ wp undoupdate list
id                      date              reason                                     contents                 size
20261228-111700-ZBkQQ7  2026-12-28 11:17  Before updating plugin Gallery Plus 3.0.2  gallery-plus + database  24 KB
```

It holds exactly the files the update replaces, plus a database dump. The same happens before theme and WordPress core
updates, and when you replace a plugin with an uploaded zip or run `wp plugin install <zip> --force`. In a bulk update the database is dumped once per run, and every updated item gets its own archive.

## Step 2. No backup, no update

What if the snapshot itself fails, for example on a full disk? I made the snapshot folder impossible to create and started
the same update again:

```text
Warning: UndoUpdate stopped this update because the backup failed: Cannot create the snapshot folder in uploads.
Error: No plugins updated (1 failed).
```

The plugin stayed on 3.0.2, and the home page kept answering 200.

## Step 3. Check the site, not the message

"Updated successfully" means that the files were copied. Whether the site opens is a separate question. After an update
UndoUpdate loads the home page and the login page. If they return an error, you get a red notice in the dashboard and an
e-mail with the rollback link.

![UndoUpdate page after the broken update: the home page returned HTTP 500, the snapshots are listed below](/assets/img/undo-alert.png)

The same check is available as a command, which is handy at the end of a maintenance script:

```text
$ wp undoupdate health
Error: The home page returned an error (HTTP 500).
```

## Step 4. Roll back the files first

In the dashboard press **Restore** next to the snapshot. If the dashboard does not open, do it over SSH:

```text
$ wp undoupdate restore 20261228-111700-ZBkQQ7
Success: Restored. The previous state was saved as a new snapshot.
$ wp undoupdate health
Success: The site answers normally.
```

Give it a few seconds between the two commands: PHP can keep running the old code from its cache for a moment.
Gallery Plus was back on 3.0.2, and the home page answered 200.

![After the rollback: the snapshot is restored, and the state before it is kept as a new snapshot](/assets/img/undo-restored.png)

By default a rollback restores files and leaves the database alone. That order is deliberate. The database keeps
everything that happened after the update: orders, comments, new users. A database rollback returns every table to the
moment of the snapshot, so on a shop start with the files and see if that is enough. When you do need the old database,
tick **database** or add `--with-db`.

## Changed your mind? Undo the undo

Before a restore UndoUpdate saves the current state as one more snapshot. I restored it, and version 3.1.0 came back.
That makes it safe to compare: go back, look, return.

## A short routine for update day

1. Update on a weekday morning, when someone can look at the site.
2. Update one plugin at a time if the site earns money. Then you know which one to blame.
3. After the update open the pages that matter to you: a product, the cart, the contact form.
4. If something is wrong, restore the files first.
5. Keep a full backup in another place as well. Snapshots protect updates; a lost server needs a full copy.

## Where the snapshots live

They stay on your server, in a protected folder with a random name inside `uploads`, and nothing is sent anywhere. The
5 newest are kept by default, and you can change the number. On Nginx you can also deny web access to the folder with
one rule:

```nginx
location ~* /undoupdate-[A-Za-z0-9]+/ { deny all; }
```

## Try it on your next update

1. Open [UndoUpdate in the WordPress directory](https://wordpress.org/plugins/undoupdate/) or search for "UndoUpdate" in your dashboard.
2. Activate it and update one plugin.
3. Look at **Tools - UndoUpdate**: the snapshot should be there.

Which plugin on your site are you most nervous about updating?

Do you run a shop and cannot lose orders during a rollback? [UndoUpdate Pro](https://ladomsoft.com.ua/product/ladom-undoupdate-pro/) (the page is in
Ukrainian) rolls a failed update back by itself and restores the shop database without losing orders.

**About the author.** I am a developer from Ukraine, and I build this plugin myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store with plugins for WordPress and WooCommerce.
