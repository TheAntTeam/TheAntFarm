"""The core served to other processes: a daemon owns the machine link, clients drive or watch it.

``protocol`` is plain Python (the JSON messages); ``server`` and ``client`` carry them over WebSocket on
QtCore. Another transport can be added beside them with the same messages.
"""
