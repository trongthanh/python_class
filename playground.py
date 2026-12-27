"""Save-to-replay support for trusted local classroom code, not a sandbox."""

from pathlib import Path
import traceback


class Playground:
    def __init__(self, path):
        self.path = Path(path).resolve()
        self.source = None
        self.round_number = 1
        self.world = None
        self.error = ''
        self.revision = 0
        self.poll(force=True)

    def poll(self, force=False):
        # Compare the actual bytes: rapid same-size edits can fool timestamps
        # and Python's import cache. Never import the student module at startup.
        try:
            source = self.path.read_bytes()
            if not force and source == self.source:
                return False
            self.source = source
            filename = str(self.path)
            namespace = {'__file__': filename, '__name__': self.path.stem}
            exec(compile(source, filename, 'exec'), namespace)
            candidate = namespace['build_space'](self.round_number)
            # The first two saves build the board, then the marble.
            if candidate is None:
                if self.world is not None:
                    raise ValueError('Return space, ball, target from build_space().')
                self.error = ''
                return False
            space, ball, target = candidate
            if ball is not None and (ball not in space.shapes or ball.body.mass <= 0):
                raise ValueError('Add the marble and give it density.')
        except OSError as error:
            self.source = None
            self.error = str(error)
            return False
        except Exception as error:
            lines = [frame.lineno for frame in traceback.extract_tb(error.__traceback__)
                     if frame.filename == filename]
            line = getattr(error, 'lineno', None) or (lines[-1] if lines else '?')
            message = error.msg if isinstance(error, SyntaxError) else str(error)
            self.error = f'{self.path.name}:{line}  {type(error).__name__}: {message}'
            return False

        self.world = space, ball, target
        self.error = ''
        self.revision += 1
        return True
