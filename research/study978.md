# Study 978: telling look-alike versions apart

Written after the practice runs, so this is a record and not a lock.

977 scores a list against 97 models at once, with one shared picture of how lists vary. Inside one company that is a poor fit: Gemini 4 versions differ in small ways that the shared picture hides. 978 leaves 977's decision alone (name something or say unknown, and which company) and then compares only that company's listed versions, using how their own lists vary. Versions within 6 points (one reply) or 4 points (two or three) form the short list.

Compared before choosing: covariance from all models, from the company, and mixtures; shrinkage .35, .5 and .7; gaps from 2 to 8. The gap trades exact answers against wrong ones, and 4 to 6 keeps wrong versions low.
