"""The shared kernel: the *only* thing independent domains are allowed to share.

Keep this package small on purpose. If two domains need to share more than
a small error taxonomy, that's usually a sign they should be merged, or that
the shared concept belongs in a proper integration contract instead.
"""
