# Pespeni Lab website — how to update it

This is the source for **https://pespenilab.org**. You edit plain text files
(Markdown and YAML) right here on GitHub. After you click **Commit changes**,
GitHub rebuilds the site and it goes live within a couple of minutes. You can
watch progress under the **Actions** tab (a green check means it's live).

**To edit any file:** open it, click the pencil icon, make your change, then
click **Commit changes**. **To add a photo:** open the right folder in `images/`,
click **Add file → Upload files**, and drag the photo in.

Tip: copy an existing entry and change the words. In YAML files, keep the
indentation lined up exactly like the entries around it.

---

## Add a news post or event

Create a new file in the `news/` folder (**Add file → Create new file**) named
`YYYY-MM-DD-short-title.md`, for example `news/2027-02-14-nsf-career-award.md`:

```markdown
---
title: Melissa receives an NSF CAREER award!
date: 2027-02-14
image: images/news/2027-02-14-career.jpg
---

Write the post here in **Markdown**. Add [links](https://example.org) and more photos:

![Short description of the photo](/images/news/2027-02-14-lab.jpg)
```

- `image` (optional) is the photo shown on the news cards. Upload it to `images/news/` first.
- The three newest posts appear on the home page automatically.
- To embed a YouTube video, put `{{youtube:VIDEO_ID}}` on its own line.

## Add a person

Upload a photo to `images/people/` (portrait orientation works best), then
open `_data/people.yml` and add an entry under `current:`:

```yaml
  - name: Jordan Lee
    role: PhD Student
    photo: images/people/jordan-lee.jpg
    bio: Jordan studies thermal tolerance in copepods. Outside the lab, ...
```

## Move someone to alumni

Cut their entry from `current:` and add it under `alumni:` like this:

```yaml
  - name: Jordan Lee
    group: Former graduate students
    photo: images/people/jordan-lee.jpg
    in_lab: PhD, 2031
    now: Assistant Professor, Some University
```

`group` must match one of: `Former postdocs`, `Former graduate students`,
`Former undergraduates, interns, and staff` (or invent a new group name).
Alumni with a `now:` line can appear in "Where our alumni go" on the home page.

## Add a paper

Open `_data/publications.yml` and add an entry at the top:

```yaml
- year: 2027
  authors: Lee, J.(G), Sadler, D.(P), and Pespeni, M.H.
  title: Title of the paper
  journal: Molecular Ecology, 36(2), e17000
  link: https://doi.org/10.xxxx/xxxxx
  featured: true
```

- Mark lab mentees with `(P)` postdoc, `(G)` graduate student, `(U)` undergraduate or
  `(R)` research assistant right after their initials; the site underlines them.
- `status: in review` or `status: accepted` adds a small tag. Remove it once published.
- `featured: true` puts the paper in "Selected publications" on the home page
  (the first five featured papers are shown).
- Optional press links:

```yaml
  press:
    - label: UVM press release
      url: https://www.uvm.edu/...
```

## Change other things

| To change… | Edit |
|---|---|
| Home page headline, intro text, highlight strip, hero photo, lab photo | `_config.yml` |
| Research themes (home cards and Research page) | `_data/research.yml` |
| Join us page | `pages/join.md` |
| Resources page | `pages/resources.md` |
| Photos page | `_data/photos.yml` (and upload images to `images/photos/`) |
| PDFs and other downloads (CV, etc.) | `files/` |
| Colors, fonts, layout | `assets/site.css` and `templates/` (ask for help) |

## Update your CV

1. Save the new PDF as `files/Pespeni_CV.pdf`, replacing the old one.
2. In `_data/people.yml`, change the month and year in your CV link:
   `label: CV (PDF, updated December 2026)`.
3. Commit and push. Visitors get the new CV right away.

## If something goes wrong

If the **Actions** tab shows a red ✗, the site keeps showing the last good
version. Click the failed run to see the error. It is almost always a YAML
indentation slip or a missing `---` line. Fix the file and commit again.
