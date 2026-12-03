Projects endpoint
=================

.. py:currentmodule:: lokalise.client_vantage
  
`List projects documentation <https://developers.lokalise.com/reference/get_v1-teams-teamid-projects>`_.

`Get a project documentation <https://developers.lokalise.com/reference/get_v1-projects-projectid>`_.

Fetch all projects
------------------

.. py:function:: projects(team_id: str, params=None)

  :param str team_id: ID of the team.
  :param dict params: (optional) Pagination parameters.
  :return: Collection of projects.

Example:

.. code-block:: python

  projects = client.projects("team-id", params={"limit": 10})
  projects[0].project_id
  projects[0].name

Fetch a single project
----------------------

.. py:function:: project(project_id: str)

  :param str project_id: ID of the project.
  :return: Project model.

Example:

.. code-block:: python

  project = client.project("project-id")
  project.name
  project.base_language
  project.target_languages
  project.translation_settings