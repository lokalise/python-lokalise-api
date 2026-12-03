Tasks endpoint
==============

.. py:currentmodule:: lokalise.client_vantage
  
`Tasks documentation <https://developers.lokalise.com/reference/get_v1-teams-teamid-projects-projectid-tasks>`_.

Fetch tasks
-----------

.. py:function:: tasks(team_id: str, project_id: str, params=None)

  :param str team_id: ID of the team.
  :param str project_id: ID of the project.
  :param dict params: (optional) Filtering and pagination parameters.
  :return: Collection of tasks.

Example:

.. code-block:: python

  tasks = client.tasks("team-id", "project-id", params={"limit": 10})
  tasks[0].title
  tasks[0].status
  tasks[0].task_assignments