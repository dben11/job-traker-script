# ============================================================
# DOCKERFILE — builds a portable image containing Python + tracker.py
# ============================================================
#
# DOCKER CONCEPT:
#   A Dockerfile is a RECIPE. Each line is an INSTRUCTION.
#   When you run "docker build", Docker reads top-to-bottom and creates
#   an IMAGE (a read-only template). An image is NOT a running program;
#   it is the packaged result. "docker run" turns it into a CONTAINER.

# FROM — the base image you start from.
# WHAT: a minimal Linux image that already has Python 3.12 installed.
# WHY: we don't want to install Linux + Python from scratch.
# "-slim" means no extra dev tools; smaller image, faster to pull.
FROM python:3.12-slim

# WORKDIR — sets the working directory INSIDE the container.
# WHAT: every subsequent COPY/RUN/CMD happens relative to /app.
# WHY: keeps files out of the root filesystem and gives a clean location.
WORKDIR /app

# COPY — copies files from your machine (build context) into the image.
# WHAT: "COPY <source> <destination>"
# WHY: the image needs your script inside it. We copy tracker.py into /app/.
COPY tracker.py .

# CMD — the default command when a container starts from this image.
# WHAT: runs "python3 tracker.py" when you "docker run" the image.
# WHY: makes the image self-contained — the container knows what to execute.
# NOTE: use JSON array form ["python3", "tracker.py"] (exec form).
CMD ["python3", "tracker.py"]