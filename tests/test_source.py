import subprocess
from pathlib import Path

import pytest
from worker.source import STAGES, branch_name, build_root, checkout, detect, dockerfile, repository, transition

SAMPLES=Path(__file__).resolve().parents[1]/"sample-apps"


@pytest.mark.parametrize("sample,framework",[("static","static"),("vite","vite"),("fastapi","fastapi"),("flask","flask"),("express","node"),("custom","custom")])
def test_samples(sample,framework):
    root=SAMPLES/sample
    assert detect(root)==framework
    recipe=dockerfile(root,framework,{"port":8080})
    assert "FROM " in recipe and "CMD " in recipe


@pytest.mark.parametrize("value",["file:///etc","https://github.com@localhost/a/b","-x","https://evil.test/o/r","https://github.com/a/..","sample:../other"])
def test_reject_source(value):
    with pytest.raises(ValueError):
        repository(value)


@pytest.mark.parametrize("value",["--help","a..b","a b","a.lock"])
def test_reject_branch(value):
    with pytest.raises(ValueError):
        branch_name(value)


def test_checkout(tmp_path):
    bare=tmp_path/"static.git"
    repo=tmp_path/"repo"
    subprocess.run(["git","init","-qb","main",repo],check=True)
    (repo/"index.html").write_text("real checkout")
    subprocess.run(["git","-C",repo,"add","."],check=True)
    subprocess.run(["git","-C",repo,"-c","user.name=T","-c","user.email=t@local","commit","-qm","seed"],check=True)
    subprocess.run(["git","clone","-q","--bare",repo,bare],check=True)
    dest=tmp_path/"new"
    sha=checkout("sample:static","main",dest,samples=tmp_path)
    assert len(sha)==40 and (dest/"index.html").read_text()=="real checkout"
    with pytest.raises(subprocess.CalledProcessError):
        checkout("sample:static","missing",tmp_path/"missing",samples=tmp_path)


def test_build_root(tmp_path):
    repo=tmp_path/"repo"
    repo.mkdir()
    assert build_root(repo,".")==repo
    for path in ["..","/etc","missing"]:
        with pytest.raises(ValueError):
            build_root(repo,path)
    (repo/"link").symlink_to(tmp_path)
    with pytest.raises(ValueError):
        build_root(repo,".")


def test_state_machine():
    for old,new in zip(STAGES,STAGES[1:]):
        assert transition(old,new)==new
    for old,new in [("LIVE","BUILDING"),("QUEUED","LIVE"),("FAILED","QUEUED")]:
        with pytest.raises(ValueError):
            transition(old,new)
