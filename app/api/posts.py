# from flask import jsonify,request,url_for,current_app
# # from app.models import Post,User
# from app.api import bp
# import time
# # from app.api.errors import bad_request
# # from app import db
# # import pandas as pd
# # from app.agent_call.external import doy_to_date
# # import time
# # from app.api.auth import token_auth
# # import json
# # from app.posting.linkedin_post import post_linkedin
# # from app.posting.twitter_post import post_thread
# from app.agent_call.graph import graph


# # graph.invoke({"messages": [{"role": "user","content": "What does Nigeria tax law say about taxation on borrowed money?"}]},config=config)

# @bp.route('/chat', methods=['POST'])
# def create_chat():
#     # username = 'rashadmin'
#     # user_id = User.query.filter_by(username=username).first_or_404().id
#     # if user_id is None:
#     #     return bad_request('User does not exist')
#     # post = Post()
#     # post.from_dict(info)
#     # db.session.add(post)
#     # db.session.commit()
#     # response = jsonify(post.to_dict())
#     thread_id = hex(int(time.time()))
#     config = {'configurable':{'thread_id':thread_id}}
#     graph.invoke({"messages": [{"role": "user","content": "Hello"}]},config=config)
#     response = jsonify(f'Success Created Chat : thread_id : {thread_id}')
#     response.status_code = 201
#     response.headers['Location'] = url_for('api.get_chat', thread_id=thread_id)
#     return response


# @bp.route('/chat/<thread_id>', methods=['GET'])
# def get_chat(thread_id):
#     messages = []
#     config = {'configurable':{'thread_id':thread_id}}
#     for message in graph.get_state(config=config).values['messages']:
#         if message.type == 'human':
#             messages.append({'role':'human','content':message.content})
#         elif message.type =='ai':
#             if len(message.tool_calls) == 0:
#                 messages.append({'role':'agent','content':message.content})

#     return jsonify(messages)

# # @bp.route('/posts', methods=['GET'])
# # def get_posts():
# #     page = request.args.get('page', 1, type=int)
# #     per_page = min(request.args.get('per_page', 10, type=int), 100)
# #     data = Post.to_collection_dict(Post.query, page, per_page,
# #                                    'api.get_posts')
# #     return jsonify(data)

# @bp.route('/chat/<thread_id>', methods=['PUT'])
# # @token_auth.login_required
# def update_chat(thread_id):
#     # post = Post.query.get_or_404(id)
#     data = request.get_json() or {}
#     # post.from_dict(data)
#     # db.session.commit()
#     message = data['message']
#     config = {'configurable':{'thread_id':thread_id}}
#     graph.invoke({"messages": [{"role": "user","content": message}]},config=config)
#     response = jsonify(f'Success Updated chat  : thread_id : {thread_id}')
#     response.status_code = 201
#     response.headers['Location'] = url_for('api.get_chat', thread_id=thread_id)
#     return response

