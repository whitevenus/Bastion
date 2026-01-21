import json


json_data = '{"id": "eb03b63a-e889-4930-99c5-c241ba43c9ac", "lock": false, "name": "TestFlow", "tags": ["General"], "type": "collection", "response": {}, "file_name": null, "flowGraph": {"edges": [{"id": "775345645b4e1b97fc75e3aee47b3d0d", "data": {"name": ""}, "type": "", "source": "553d5ccf-1100-432d-8b4d-df3fc4690e8c", "target": "3a33b396-537f-4161-b8af-791dc1ff10a5", "sourceHandle": "payload", "targetHandle": "payload"}], "nodes": [{"id": "3a33b396-537f-4161-b8af-791dc1ff10a5", "data": {"spec": {"id": "5ea4ba23181b36febce3428924b56f6b", "form": null, "init": {"append": {"target1": "source1", "target2": "source2"}, "remove": {"target": ["item1", "item2"]}}, "node": {"on_create": null, "on_remove": null}, "skip": false, "author": "Risto Kowaczewski", "inputs": ["payload"], "manual": "append_remove_trait_action", "module": "tracardi.process_engine.action.v1.traits.append_trait_action", "license": "MIT + CC", "outputs": ["payload", "error"], "version": "0.1", "run_once": {"ttl": 0, "type": "value", "value": "", "enabled": false}, "className": "AppendTraitAction", "block_flow": false, "microservice": {"plugin": {"id": "", "name": "", "resource": {}}, "server": {"resource": {"id": "", "name": ""}, "credentials": {"test": {}, "production": {}}}, "service": {"id": "", "name": ""}}, "on_error_continue": false, "run_in_background": false, "join_input_payload": false, "append_input_payload": false, "on_connection_error_repeat": 1}, "debug": false, "start": false, "metadata": {"pro": false, "desc": "Appends/Removes trait to/from given destination", "icon": "append", "name": "Append/Remove data", "tags": ["traits", "profile", "reference", "data"], "type": "flowNode", "brand": "Tracardi", "group": ["Data processing"], "width": 300, "height": 100, "remote": false, "purpose": ["collection"], "frontend": false, "keywords": [], "commercial": false, "emits_event": {}, "documentation": {"inputs": {"payload": {"desc": "This port takes any JSON-like object."}}, "outputs": {"error": {"desc": "This port returns error if appending was not successful."}, "payload": {"desc": "This port returns given payload with traits appended or removed according to configuration."}}, "tutorial": null}}}, "type": "flowNode", "position": {"x": 255.0, "y": 148.4375}}, {"id": "553d5ccf-1100-432d-8b4d-df3fc4690e8c", "data": {"spec": {"id": "01e502a4ba981b5b1d454b478a3c49a9", "form": {"title": null, "groups": [{"name": "Calculations", "fields": [{"id": "calc_dsl", "name": "Calculation equations", "required": false, "component": {"type": "textarea", "props": {"label": "Calculations"}}, "validation": null, "description": "One calculation per line. Example: profile@aux.counters.my_count = profile@aaux.visits + 1"}], "description": "Calculations are made in a simple domain specific language. See documentation for details."}], "submit": null, "default": {}}, "init": {"calc_dsl": ""}, "node": {"on_create": null, "on_remove": null}, "skip": false, "author": "Risto Kowaczewski", "inputs": ["payload"], "manual": "calculator_action", "module": "tracardi.process_engine.action.v1.calculator_action", "license": "MIT + CC", "outputs": ["payload"], "version": "0.8.2", "run_once": {"ttl": 0, "type": "value", "value": "", "enabled": false}, "className": "CalculatorAction", "block_flow": false, "microservice": {"plugin": {"id": "", "name": "", "resource": {}}, "server": {"resource": {"id": "", "name": ""}, "credentials": {"test": {}, "production": {}}}, "service": {"id": "", "name": ""}}, "on_error_continue": false, "run_in_background": false, "join_input_payload": false, "append_input_payload": false, "on_connection_error_repeat": 1}, "debug": false, "start": false, "metadata": {"pro": false, "desc": "Calculates new values. Adds, subtracts, divides, and multiplies values.", "icon": "calculator", "name": "Calculator", "tags": [], "type": "flowNode", "brand": "Tracardi", "group": ["Data processing"], "width": 300, "height": 100, "remote": false, "purpose": ["collection", "segmentation"], "frontend": false, "keywords": ["math"], "commercial": false, "emits_event": {}, "documentation": {"inputs": {"payload": {"desc": "This port takes payload object."}}, "outputs": {"payload": {"desc": "Returns result of calculations."}}, "tutorial": null}}}, "type": "flowNode", "position": {"x": 157.0, "y": 41.4375}}, {"id": "25855e16-60ca-4f2c-8670-8086d13989ea", "data": {"spec": {"id": "b41d0106a77c6dcc3e84db763d16b4f6", "form": {"title": null, "groups": [{"name": "S3 Upload Configuration", "fields": [{"id": "aws_access_key_id", "name": "AWS Access Key ID", "required": false, "component": {"type": "password", "props": {"label": "AWS Access Key ID"}}, "validation": null, "description": "AWS Access Key ID"}, {"id": "aws_secret_access_key", "name": "AWS Secret Access Key", "required": false, "component": {"type": "password", "props": {"label": "AWS Secret Access Key"}}, "validation": null, "description": "AWS Secret Access Key"}, {"id": "s3_bucket", "name": "S3 Bucket", "required": false, "component": {"type": "text", "props": {"label": "S3 Bucket"}}, "validation": null, "description": "S3 Bucket to upload JSON data"}], "description": "Configure AWS credentials and S3 details"}], "submit": null, "default": {}}, "init": {"s3_bucket": "", "aws_access_key_id": "", "aws_secret_access_key": ""}, "node": {"on_create": null, "on_remove": null}, "skip": false, "author": "Eqwile", "inputs": ["payload"], "manual": "s3_segment_upload", "module": "tracardi.process_engine.action.v1.connectors.aws.s3.upload_segments.plugin", "license": "MIT", "outputs": ["success", "error"], "version": "0.9.0", "run_once": {"ttl": 0, "type": "value", "value": "", "enabled": false}, "className": "S3SegmentsUploaderPlugin", "block_flow": false, "microservice": {"plugin": {"id": "", "name": "", "resource": {}}, "server": {"resource": {"id": "", "name": ""}, "credentials": {"test": {}, "production": {}}}, "service": {"id": "", "name": ""}}, "on_error_continue": false, "run_in_background": false, "join_input_payload": false, "append_input_payload": false, "on_connection_error_repeat": 1}, "debug": false, "start": false, "metadata": {"pro": false, "desc": "Uploads user profile segments to S3 as JSON.", "icon": "aws", "name": "S3 Segments Uploader Plugin", "tags": [], "type": "flowNode", "brand": "Tracardi", "group": ["AWS"], "width": 300, "height": 100, "remote": false, "purpose": ["collection", "segmentation"], "frontend": false, "keywords": [], "commercial": false, "emits_event": {}, "documentation": null}}, "type": "flowNode", "position": {"x": 147.0, "y": 339.46875}}, {"id": "3dcb84a1-feb5-4f59-8304-ef0439ff3f36", "data": {"spec": {"id": "6c74bfc967acda2f96a5e963d4bf13f3", "form": {"title": null, "groups": [{"name": null, "fields": [{"id": "delete", "name": "Delete fields", "required": false, "component": {"type": "listOfDotPaths", "props": {"label": "Path to field"}}, "validation": null, "description": "Type a list of fields that must be deleted."}], "description": null}], "submit": null, "default": {}}, "init": {"delete": []}, "node": {"on_create": null, "on_remove": null}, "skip": false, "author": "Risto Kowaczewski", "inputs": ["payload"], "manual": "delete_data", "module": "tracardi.process_engine.action.v1.traits.delete_trait_action", "license": "MIT + CC", "outputs": ["payload"], "version": "0.1", "run_once": {"ttl": 0, "type": "value", "value": "", "enabled": false}, "className": "DeleteTraitAction", "block_flow": false, "microservice": {"plugin": {"id": "", "name": "", "resource": {}}, "server": {"resource": {"id": "", "name": ""}, "credentials": {"test": {}, "production": {}}}, "service": {"id": "", "name": ""}}, "on_error_continue": false, "run_in_background": false, "join_input_payload": false, "append_input_payload": false, "on_connection_error_repeat": 1}, "debug": false, "start": false, "metadata": {"pro": false, "desc": "Deletes data from internal state of the workflow.", "icon": "remove", "name": "Delete data", "tags": ["traits", "profile", "data"], "type": "flowNode", "brand": "Tracardi", "group": ["Data processing"], "width": 300, "height": 100, "remote": false, "purpose": ["collection"], "frontend": false, "keywords": [], "commercial": false, "emits_event": {}, "documentation": {"inputs": {"payload": {"desc": "This port takes any JSON-like object."}}, "outputs": {"payload": {"desc": "This port returns given payload with selected fields deleted."}}, "tutorial": null}}}, "type": "flowNode", "position": {"x": 680.5, "y": 127.96875}}]}, "timestamp": "2025-12-30T10:23:33", "wf_schema": {"uri": "http://www.tracardi.com/2021/WFSchema", "version": "1.1.x", "server_version": "1.1.x"}, "description": "测试流程功能", "deploy_timestamp": null}'


result = json.loads(json_data)

print(result)

result = {
    "id": "eb03b63a-e889-4930-99c5-c241ba43c9ac",
    "lock": False,
    "name": "TestFlow",
    "tags": ["General"],
    "type": "collection",
    "response": {},
    "file_name": None,
    "flowGraph": {
        "edges": [
            {
                "id": "775345645b4e1b97fc75e3aee47b3d0d",
                "data": {"name": ""},
                "type": "",
                "source": "553d5ccf-1100-432d-8b4d-df3fc4690e8c",
                "target": "3a33b396-537f-4161-b8af-791dc1ff10a5",
                "sourceHandle": "payload",
                "targetHandle": "payload",
            }
        ],
        "nodes": [
            {
                "id": "3a33b396-537f-4161-b8af-791dc1ff10a5",
                "data": {
                    "spec": {
                        "id": "5ea4ba23181b36febce3428924b56f6b",
                        "form": None,
                        "init": {
                            "append": {"target1": "source1", "target2": "source2"},
                            "remove": {"target": ["item1", "item2"]},
                        },
                        "node": {"on_create": None, "on_remove": None},
                        "skip": False,
                        "author": "Risto Kowaczewski",
                        "inputs": ["payload"],
                        "manual": "append_remove_trait_action",
                        "module": "tracardi.process_engine.action.v1.traits.append_trait_action",
                        "license": "MIT + CC",
                        "outputs": ["payload", "error"],
                        "version": "0.1",
                        "run_once": {
                            "ttl": 0,
                            "type": "value",
                            "value": "",
                            "enabled": False,
                        },
                        "className": "AppendTraitAction",
                        "block_flow": False,
                        "microservice": {
                            "plugin": {"id": "", "name": "", "resource": {}},
                            "server": {
                                "resource": {"id": "", "name": ""},
                                "credentials": {"test": {}, "production": {}},
                            },
                            "service": {"id": "", "name": ""},
                        },
                        "on_error_continue": False,
                        "run_in_background": False,
                        "join_input_payload": False,
                        "append_input_payload": False,
                        "on_connection_error_repeat": 1,
                    },
                    "debug": False,
                    "start": False,
                    "metadata": {
                        "pro": False,
                        "desc": "Appends/Removes trait to/from given destination",
                        "icon": "append",
                        "name": "Append/Remove data",
                        "tags": ["traits", "profile", "reference", "data"],
                        "type": "flowNode",
                        "brand": "Tracardi",
                        "group": ["Data processing"],
                        "width": 300,
                        "height": 100,
                        "remote": False,
                        "purpose": ["collection"],
                        "frontend": False,
                        "keywords": [],
                        "commercial": False,
                        "emits_event": {},
                        "documentation": {
                            "inputs": {
                                "payload": {
                                    "desc": "This port takes any JSON-like object."
                                }
                            },
                            "outputs": {
                                "error": {
                                    "desc": "This port returns error if appending was not successful."
                                },
                                "payload": {
                                    "desc": "This port returns given payload with traits appended or removed according to configuration."
                                },
                            },
                            "tutorial": None,
                        },
                    },
                },
                "type": "flowNode",
                "position": {"x": 255.0, "y": 148.4375},
            },
            {
                "id": "553d5ccf-1100-432d-8b4d-df3fc4690e8c",
                "data": {
                    "spec": {
                        "id": "01e502a4ba981b5b1d454b478a3c49a9",
                        "form": {
                            "title": None,
                            "groups": [
                                {
                                    "name": "Calculations",
                                    "fields": [
                                        {
                                            "id": "calc_dsl",
                                            "name": "Calculation equations",
                                            "required": False,
                                            "component": {
                                                "type": "textarea",
                                                "props": {"label": "Calculations"},
                                            },
                                            "validation": None,
                                            "description": "One calculation per line. Example: profile@aux.counters.my_count = profile@aaux.visits + 1",
                                        }
                                    ],
                                    "description": "Calculations are made in a simple domain specific language. See documentation for details.",
                                }
                            ],
                            "submit": None,
                            "default": {},
                        },
                        "init": {"calc_dsl": ""},
                        "node": {"on_create": None, "on_remove": None},
                        "skip": False,
                        "author": "Risto Kowaczewski",
                        "inputs": ["payload"],
                        "manual": "calculator_action",
                        "module": "tracardi.process_engine.action.v1.calculator_action",
                        "license": "MIT + CC",
                        "outputs": ["payload"],
                        "version": "0.8.2",
                        "run_once": {
                            "ttl": 0,
                            "type": "value",
                            "value": "",
                            "enabled": False,
                        },
                        "className": "CalculatorAction",
                        "block_flow": False,
                        "microservice": {
                            "plugin": {"id": "", "name": "", "resource": {}},
                            "server": {
                                "resource": {"id": "", "name": ""},
                                "credentials": {"test": {}, "production": {}},
                            },
                            "service": {"id": "", "name": ""},
                        },
                        "on_error_continue": False,
                        "run_in_background": False,
                        "join_input_payload": False,
                        "append_input_payload": False,
                        "on_connection_error_repeat": 1,
                    },
                    "debug": False,
                    "start": False,
                    "metadata": {
                        "pro": False,
                        "desc": "Calculates new values. Adds, subtracts, divides, and multiplies values.",
                        "icon": "calculator",
                        "name": "Calculator",
                        "tags": [],
                        "type": "flowNode",
                        "brand": "Tracardi",
                        "group": ["Data processing"],
                        "width": 300,
                        "height": 100,
                        "remote": False,
                        "purpose": ["collection", "segmentation"],
                        "frontend": False,
                        "keywords": ["math"],
                        "commercial": False,
                        "emits_event": {},
                        "documentation": {
                            "inputs": {
                                "payload": {"desc": "This port takes payload object."}
                            },
                            "outputs": {
                                "payload": {"desc": "Returns result of calculations."}
                            },
                            "tutorial": None,
                        },
                    },
                },
                "type": "flowNode",
                "position": {"x": 157.0, "y": 41.4375},
            },
            {
                "id": "25855e16-60ca-4f2c-8670-8086d13989ea",
                "data": {
                    "spec": {
                        "id": "b41d0106a77c6dcc3e84db763d16b4f6",
                        "form": {
                            "title": None,
                            "groups": [
                                {
                                    "name": "S3 Upload Configuration",
                                    "fields": [
                                        {
                                            "id": "aws_access_key_id",
                                            "name": "AWS Access Key ID",
                                            "required": False,
                                            "component": {
                                                "type": "password",
                                                "props": {"label": "AWS Access Key ID"},
                                            },
                                            "validation": None,
                                            "description": "AWS Access Key ID",
                                        },
                                        {
                                            "id": "aws_secret_access_key",
                                            "name": "AWS Secret Access Key",
                                            "required": False,
                                            "component": {
                                                "type": "password",
                                                "props": {
                                                    "label": "AWS Secret Access Key"
                                                },
                                            },
                                            "validation": None,
                                            "description": "AWS Secret Access Key",
                                        },
                                        {
                                            "id": "s3_bucket",
                                            "name": "S3 Bucket",
                                            "required": False,
                                            "component": {
                                                "type": "text",
                                                "props": {"label": "S3 Bucket"},
                                            },
                                            "validation": None,
                                            "description": "S3 Bucket to upload JSON data",
                                        },
                                    ],
                                    "description": "Configure AWS credentials and S3 details",
                                }
                            ],
                            "submit": None,
                            "default": {},
                        },
                        "init": {
                            "s3_bucket": "",
                            "aws_access_key_id": "",
                            "aws_secret_access_key": "",
                        },
                        "node": {"on_create": None, "on_remove": None},
                        "skip": False,
                        "author": "Eqwile",
                        "inputs": ["payload"],
                        "manual": "s3_segment_upload",
                        "module": "tracardi.process_engine.action.v1.connectors.aws.s3.upload_segments.plugin",
                        "license": "MIT",
                        "outputs": ["success", "error"],
                        "version": "0.9.0",
                        "run_once": {
                            "ttl": 0,
                            "type": "value",
                            "value": "",
                            "enabled": False,
                        },
                        "className": "S3SegmentsUploaderPlugin",
                        "block_flow": False,
                        "microservice": {
                            "plugin": {"id": "", "name": "", "resource": {}},
                            "server": {
                                "resource": {"id": "", "name": ""},
                                "credentials": {"test": {}, "production": {}},
                            },
                            "service": {"id": "", "name": ""},
                        },
                        "on_error_continue": False,
                        "run_in_background": False,
                        "join_input_payload": False,
                        "append_input_payload": False,
                        "on_connection_error_repeat": 1,
                    },
                    "debug": False,
                    "start": False,
                    "metadata": {
                        "pro": False,
                        "desc": "Uploads user profile segments to S3 as JSON.",
                        "icon": "aws",
                        "name": "S3 Segments Uploader Plugin",
                        "tags": [],
                        "type": "flowNode",
                        "brand": "Tracardi",
                        "group": ["AWS"],
                        "width": 300,
                        "height": 100,
                        "remote": False,
                        "purpose": ["collection", "segmentation"],
                        "frontend": False,
                        "keywords": [],
                        "commercial": False,
                        "emits_event": {},
                        "documentation": None,
                    },
                },
                "type": "flowNode",
                "position": {"x": 147.0, "y": 339.46875},
            },
            {
                "id": "3dcb84a1-feb5-4f59-8304-ef0439ff3f36",
                "data": {
                    "spec": {
                        "id": "6c74bfc967acda2f96a5e963d4bf13f3",
                        "form": {
                            "title": None,
                            "groups": [
                                {
                                    "name": None,
                                    "fields": [
                                        {
                                            "id": "delete",
                                            "name": "Delete fields",
                                            "required": False,
                                            "component": {
                                                "type": "listOfDotPaths",
                                                "props": {"label": "Path to field"},
                                            },
                                            "validation": None,
                                            "description": "Type a list of fields that must be deleted.",
                                        }
                                    ],
                                    "description": None,
                                }
                            ],
                            "submit": None,
                            "default": {},
                        },
                        "init": {"delete": []},
                        "node": {"on_create": None, "on_remove": None},
                        "skip": False,
                        "author": "Risto Kowaczewski",
                        "inputs": ["payload"],
                        "manual": "delete_data",
                        "module": "tracardi.process_engine.action.v1.traits.delete_trait_action",
                        "license": "MIT + CC",
                        "outputs": ["payload"],
                        "version": "0.1",
                        "run_once": {
                            "ttl": 0,
                            "type": "value",
                            "value": "",
                            "enabled": False,
                        },
                        "className": "DeleteTraitAction",
                        "block_flow": False,
                        "microservice": {
                            "plugin": {"id": "", "name": "", "resource": {}},
                            "server": {
                                "resource": {"id": "", "name": ""},
                                "credentials": {"test": {}, "production": {}},
                            },
                            "service": {"id": "", "name": ""},
                        },
                        "on_error_continue": False,
                        "run_in_background": False,
                        "join_input_payload": False,
                        "append_input_payload": False,
                        "on_connection_error_repeat": 1,
                    },
                    "debug": False,
                    "start": False,
                    "metadata": {
                        "pro": False,
                        "desc": "Deletes data from internal state of the workflow.",
                        "icon": "remove",
                        "name": "Delete data",
                        "tags": ["traits", "profile", "data"],
                        "type": "flowNode",
                        "brand": "Tracardi",
                        "group": ["Data processing"],
                        "width": 300,
                        "height": 100,
                        "remote": False,
                        "purpose": ["collection"],
                        "frontend": False,
                        "keywords": [],
                        "commercial": False,
                        "emits_event": {},
                        "documentation": {
                            "inputs": {
                                "payload": {
                                    "desc": "This port takes any JSON-like object."
                                }
                            },
                            "outputs": {
                                "payload": {
                                    "desc": "This port returns given payload with selected fields deleted."
                                }
                            },
                            "tutorial": None,
                        },
                    },
                },
                "type": "flowNode",
                "position": {"x": 680.5, "y": 127.96875},
            },
        ],
    },
    "timestamp": "2025-12-30T10:23:33",
    "wf_schema": {
        "uri": "http://www.tracardi.com/2021/WFSchema",
        "version": "1.1.x",
        "server_version": "1.1.x",
    },
    "description": "测试流程功能",
    "deploy_timestamp": None,
}
