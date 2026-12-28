# ReCCoS website

Site of the **Research Colloquium in Computer Sciences (ReCCoS)**, Pusat Pengajian Sains Pengkomputeran, Fakulti Sains Komputer dan Matematik, UiTM Cawangan Perlis.

**Live:** https://reccos-uitm.github.io/

GitHub Pages rebuilds the site about a minute after every change to the `main` branch. There is no server, database or login. Most updates are edits to text files in `_data/`, which you can make in GitHub's web editor (open the file, click the pencil, then **Commit changes**).

## Addresses

| Address | Page |
|---|---|
| `/` | Opens the current edition in the reader's language |
| `/1/`, `/2/` … | Edition pages in English |
| `/ms/1/`, `/ms/2/` … | The same pages in Bahasa Melayu |
| `/1/proceedings/`, `/ms/1/proceedings/` | Proceedings volume of an edition |
| `/1/papers/rc1-001/` | One paper (English only, one address in both languages) |
| `/proceedings/`, `/ms/proceedings/` | All volumes |

Paper IDs (`rc<edition>-<nnn>`) follow the printed page order and never change after publication, because they appear in CVs, PRIME records and reference lists.

## Where things are

```
_config.yml              site settings; current_edition picks the edition the root opens
_data/editions.yml       one entry per edition: date, venue, status, proceedings details
_data/i18n.yml           interface labels in English (en) and Malay (ms)
_data/reccos1.yml        content of ReCCoS 1.0: stats, tracks, programme, committee, gallery, winners
_data/reccos2.yml        content of ReCCoS 2.0
_papers/1/               one file per paper (front matter + abstract), made by the split script
assets/pdf/1/            full volume PDF and one PDF per paper
assets/img/1/gallery/    gallery photos (1600 px) and thumbnails (480 px)
_layouts/, _includes/    page templates; no need to touch these for normal updates
tools/                   scripts for proceedings and photos
```

Every text that readers see is written twice, as `{ en: "...", ms: "..." }`. Fill in both.

## Common tasks

### Post the winners (on the day)
Fill in `winners:` in `_data/reccos2.yml` using the format shown in that file, then commit.

### Add event photos
1. Put the chosen photos (10–20) in a folder on your computer.
2. Run, from the repository folder:
   `python tools/prepare_photos.py "PHOTO_FOLDER" --edition 2 --out .`
   This resizes them and removes their metadata, including GPS positions.
3. Add one `gallery:` entry per photo in `_data/reccos2.yml`, with captions in both languages (see `reccos1.yml`). Add `paper: rc2-0NN` when the photo shows a booth whose paper is in the proceedings.

### Publish a proceedings volume
1. Get the ISBN and finish the volume PDF as usual.
2. Run: `python tools/split_proceedings.py "VOLUME.pdf" --edition 2 --out .`
   It writes one PDF and one `.md` file per paper. Needs `pip install pdfplumber pypdfium2`.
3. Check each file in `_papers/2/`: title, author order, `apa_authors`, `apa_title`, and fill in `track`.
   Then run `python tools/set_pdf_metadata.py --edition 2` (needs `pip install pypdf`) so each PDF carries its title, authors and keywords for Google Scholar. Add the volume title for edition 2 at the top of that script first.
4. Copy the full volume PDF to `assets/pdf/2/` and add a `proceedings:` block to edition 2 in `_data/editions.yml` (copy edition 1's and change the values).
5. Create `2/proceedings/index.md` and `ms/2/proceedings/index.md` (copy the ones in `1/`).
6. Open a pull request; a second editor reviews and merges.
7. Record the paper URLs in PRIME.

### Change the picture shown when a link is shared
WhatsApp, Facebook and Telegram show `share_image` from the edition's entry in `_data/editions.yml` (archived editions without one show their `hero` photo). To make a new card:
`python tools/make_share_image.py --logo assets/img/reccos3-logo.png --date "DD.MM.2028" --venue "VENUE" --out assets/img/3/share.png` (the logo must have a transparent background). Give a new card a new file name so apps do not show their cached copy.
Apps keep old previews for a while; Facebook's Sharing Debugger (developers.facebook.com/tools/debug) can refresh them.

### Start a new edition (e.g. ReCCoS 3.0)
1. Add an entry at the top of `_data/editions.yml` with `status: upcoming`.
2. Create `_data/reccos3.yml` (copy `reccos2.yml` and edit).
3. Create `3/index.md` and `ms/3/index.md` (copy those in `2/`, change `edition`).
4. Set `current_edition: 3` in `_config.yml`.
5. Change the previous edition to `status: archived` and give it a `hero:` photo.

## Preview on your own computer (optional)
With Ruby: `bundle install` then `bundle exec jekyll serve`, and open http://localhost:4000.
With Docker: `docker run --rm -p 4000:4000 -v "%cd%:/site" -w /site ruby:3.3 bash -c "bundle install && bundle exec jekyll serve --host 0.0.0.0"`.

## Content and licence
Proceedings content is licensed CC BY-SA 4.0; papers remain © their authors. Photos are ReCCoS committee photos; to have a photo removed, contact the site coordinator.
