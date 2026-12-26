from pathlib import Path
Import("env")
folder = Path(env.subst("$PROJECT_DIR"))
out = Path(env.subst("$BUILD_DIR")) / "web"
out.mkdir(parents=True, exist_ok=True)
html = (folder / "index.html").read_text(encoding="utf8")
assert html.count("DEVICE=false") == 1
html = html.replace("DEVICE=false", "DEVICE=true")
(out / "web.h").write_text('static const char page[] PROGMEM = R"WL(' + html + ')WL";', encoding="utf8")
env.Append(CPPPATH=[str(out)])
