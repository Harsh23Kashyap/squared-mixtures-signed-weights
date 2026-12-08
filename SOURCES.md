# Sources

- Paper: Loconte, Sladek, Mengel, Trapp, Solin, Gillis, Vergari. "Subtractive Mixture Models via Squaring: Representation and Learning." ICLR 2024. https://arxiv.org/abs/2310.00724 version v3, PDF sha256 1bc3df3b63f1b029ddac85c56996fb94ba0c2de6d457a09aa3f6f946b77cc1d3. arXiv license not checked. Used for: method, 2D experiment setup and reported results.
- OpenReview page: https://openreview.net/forum?id=xIHi5nxu9P. Used for: venue confirmation (linked from the code README; page not opened).
- Code: https://github.com/april-tools/squared-npcs commit 6074a4446fc11311b2ca3bbfd5981afafd841876, GNU GPL v3 (LICENSE file). Used for: experiment configuration (econfigs/artificial-data-continuous.json), synthetic data generators, command-line options.
- arXiv API: http://export.arxiv.org/api/query?id_list=2310.00724,2408.11778. Used for: author lists and version dates of both candidates.
- Candidate 2: Loconte, Mengel, Vergari. "Sum of Squares Circuits." https://arxiv.org/abs/2408.11778 v3. Used for: candidate listing only.
- School of Informatics staff page: https://www.inf.ed.ac.uk/people/staff/Antonio_Vergari.html. Used for: title and affiliation.
- University of Edinburgh Research Explorer: https://www.research.ed.ac.uk/en/persons/antonio-vergari. Used for: title and institute.
- Personal site: http://nolovedeeplearning.com/. Used for: research interests.
- src/smm2d.py data generators (rings, cosine, rotation) follow src/datasets/wrappers/artificial.py of https://github.com/april-tools/squared-npcs at commit 6074a4446fc11311b2ca3bbfd5981afafd841876, GPL-3.0; the models, splines and training loop are a separate implementation.
