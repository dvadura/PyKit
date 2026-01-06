import os
import pathlib
from bifexceptions import *

from git import Repo, InvalidGitRepositoryError, NoSuchPathError, Git, RemoteProgress, GitCommandError


REPO_DIRS  = []
REPO_FILES = [".gitignore"]

# ====================================================================================================================
# ====================================================================================================================
# BRepo abstraction, each BRepo instance operates on a single Repo and applies BADU standard naming rules.
# BRepo understands structure and API of Repo, that way only BRepo need be modified if Repo ever changes.
# ====================================================================================================================
# ====================================================================================================================
class BRepo(Repo):
    def __init__(self, path, prefix=None, create=False, clone=False):
        self.prefix = prefix
        self.name = os.path.basename("./"+path).capitalize()
        self.wipdir = pathlib.Path(path).absolute()

        if self.wipdir.is_dir() is False and create is True:
            self.wipdir.mkdir(mode=0o777, parents=True, exist_ok=True)
            g = Git(working_dir=self.wipdir)
            g.init()
        try:
            super().__init__(path)
        except (InvalidGitRepositoryError, NoSuchPathError) as e:
            if isinstance(e, NoSuchPathError) and clone is True:
                return
            raise PorcelainError("No git repository found at %s" % (path))

    def add_prefix(self, value):
        return self.prefix + "-" + value if self.prefix is not None else value

    #
    # Handle whole repository actions
    #
    def is_empty_repo(self):
        if self.working_dir is not None:
            return len(os.listdir(self.working_dir)) == 1
        return True

    def init_repo(self, path=None):
        if path is None:
            super().__init__(self.wipdir)
        else:
            super().__init__(path)

    def get_status(self):
        return super().git.status()

    def pull_repo(self):
        kwargs = {"all":True, "recurse-submodules":"yes"}
        for fetch_info in self.get_origin().pull(**kwargs):
            print("Pull: ", fetch_info)

    def commit_repo(self):
        # TODO:
        pass

    def push_repo(self, lref=None, rref=None):
        lref = ""   if lref is None and rref is not None else lref
        lref = lref if lref is not None else self.get_active_branch().name
        rref = rref if rref is not None else lref
        origin = self.get_origin()
        for push_info in origin.push(refspec="{}:{}".format(lref,rref), set_upstream=True):
            print("Pushed updates from branch '%s' to remote branch %s: at" % (lref, rref), list(origin.urls))
        pass

    #
    # Handle remotes
    #
    def has_remote(self, remote):
        try:
            super().remote(remote)
            return True
        except:
            pass
        return False

    def get_remote(self, remote):
        return super().remote(remote)

    def get_origin(self):
        return self.get_remote("origin")

    def add_remote(self, remote, url):
        super().create_remote(remote, url)

    def remove_remote(self, remote):
        super().delete_remote(remote)

    #
    # Handle heads
    #
    def get_refs(self, local=True):
        return super().heads if local is True else self.get_origin().refs

    def get_ref(self, head, local=True):
        head = self.add_prefix(head)
        for item in self.get_refs(local):
            if item.name == head:
                return item
        raise PorcelainNotExistsError("REF %s not found in %s refs" % (head, where(local)))

    def has_ref(self, head, local=True):
        refs = self.get_refs(local)
        head = self.add_prefix(head)
        return any(head == item.name for item in refs)

    def get_active_branch(self):
        return super().active_branch

    def add_ref(self, head):
        super().create_head(self.add_prefix(head))

    def remove_ref(self, head):
        super().delete_head(self.add_prefix(head))

    def checkout_ref(self, ref, branch=None):
        try:
            if branch is not None:
                super().git.checkout(ref, b=branch)
            else:
                super().git.checkout(ref)
            return
        except (Exception) as e:
            raise PorcelainNotExistsError(
                "head '%s' does not exist or cannot be checked out into %s, error=%s" % (ref, branch, str(e)))

    def rename_ref(self, ohead, nhead):
        head = self.get_ref(ohead)
        ohead.rename(self.add_prefix(nhead))

    #
    # Handle tags
    #
    def get_tags(self, local=True):
        return super().tags if local is True else self.get_origin().refs

    def get_tag(self, tag):
        tag = self.add_prefix(tag)
        for item in self.get_tags():
            if item.name == tag:
                return item
        raise PorcelainNotExistsError("REF %s not found in %s refs" % (tag, where(True)))

    def has_tag(self, tag):
        tags = self.get_tags()
        tag  = self.add_prefix(tag)
        return any(tag == item.name for item in tags)

    def add_tag(self, tag, message=None):
        super().create_tag(path=tag, message=message)

    def remove_tag(self, tag):
        super().delete_tag(tag)

    def checkout_tag(self, tag, branch=None):
        ref = self.get_tag(tag)
        if ref is not None:
            self.checkout_ref(ref, branch)
        else:
            raise PorcelainNotExistsError("TAG '%s' not found" % (self.add_prefix(tag)))

    def rename_tag(self, otag, ntag, message=None):
        self.remove_tag(otag)
        self.add_tag(ntag, message)

    #
    # Handle modules
    #
    def get_modules(self):
        print("xxxxxxxxxx: ", super().submodules)
        return super().submodules

    def get_module(self, module):
        for item in  self.get_modules():
            if module == item.name:
                return item
        raise PorcelainNotExistsError("MODULE %s not found" % (module))

    def has_module(self, module):
        modules = self.get_modules()
        return any(module == item.name for item in modules)

    def add_module(self, module, url, path="."):
        module = module.capitalize()
        path = os.path.join(path, module)
        super().create_submodule(module, path, url=url)
        super().index.commit("Added sub-module %s, at %s from url=%s", module, path, url)

    def removeModule(self, module):
        sm = self.get_module(module)
        sm.remove()
        super().index.commit("Removed sub-module %s, at %s from url=%s", module)

    #
    # Handle index
    #
    def add_all(self):
        self.git.add(all=True)

    def commit(self, message="No commit message"):
        self.index.commit(message=message)

# ====================================================================================================================
# ====================================================================================================================
# BPorcelain abstraction, each Porcelain instance operates on a single Repo. The Repo object applies low level
# repository operations in order to handle the high-level porcelain type operations. Porcelain manages the naming,
# and the BADU idioms used by repositories.
# ====================================================================================================================
# ====================================================================================================================
class BPorcelain(BRepo):
    def __init__(self, parent, path, create=False, clone=False):
        self.path   = os.path.basename(path).capitalize() if path is not None else "."
        self.parent = parent
        self.prefix = parent.name.upper() if parent is not None else ""
        super().__init__(self.path, prefix=self.prefix, create=create, clone=clone)

    def is_bif_repo(self):
        if super().is_empty_repo():
            return False

        for item in REPO_FILES:
            path = pathlib.Path(self.wipdir).joinpath(item)
            if not path.exists():
                return False

        for item in REPO_DIRS:
            path = pathlib.Path(self.wipdir).joinpath(item)
            if not path.exists():
                return False

        return True

    def init_bif_repo(self, url=None):
        wdir = self.wipdir
        if not super().is_empty_repo():
            raise PorcelainExistsError("INIT: Cannot init repo in non-empty directory")

        for item in BADU_FILES:
            path = pathlib.Path(wdir).joinpath(item)
            if item == ".gitignore":
                add_dotignore(self, self.name)
            else:
                path.touch()

        for item in BADU_DIRS:
            path = pathlib.Path(wdir).joinpath(item)
            readme = path.joinpath("readme.md")
            if not readme.exists():
                path.mkdir(mode=0o777, parents=True, exist_ok=True)
                readme.open('a').close()

        super().add_all()
        super().commit("%s: Initial commit of BADU compliant tree structure" % (pathlib.PurePath(__file__).stem))

        if url is not None:
            if super().has_remote("origin") is False:
                super().add_remote("origin", url)
            super().push_repo()

    #
    # Top level object operations
    #
    def p_branch(self, branch=None, remove=False):
        if branch is None:
            raise PorcelainMissingParameterError("Must name branch to add or remove")

        if remove is False:
            if super().has_ref(branch, local=True) or super().has_ref(branch, local=False):
                raise PorcelainExistsError("Branch '%s' already exists in local or remote, aborting add" % branch)
            super().add_ref(branch)
        else:
            if not super().has_ref(branch, local=True):
                raise PorcelainNotExistsError("Branch '%s' must exists in local and remote, aborting add" % branch)
            super().remove_ref(branch)

    def p_tag(self):
        pass

    def p_module(self):
        pass

    #
    # Top level project actions
    #
    def p_create(self):
        pass

    def p_clone(self):
        pass

    def p_pull(self):
        pass

    def p_ush(self):
        pass

    def p_commit(self, msg=None):
        pass

    def p_add(self):
        pass

    def p_reset(self):
        pass

    def p_merge(self):
        pass

    def p_status(self):
        pass

