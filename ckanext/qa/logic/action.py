import logging

import ckan.plugins as p
from ckanext.archiver.model import Archival
from ckanext.qa.model import QA, aggregate_qa_for_a_dataset

log = logging.getLogger(__name__)
_ = p.toolkit._


@p.toolkit.side_effect_free
def qa_resource_show(context, data_dict):
    '''
    Returns the QA and Archival information for a package or resource.
    '''
    
    p.toolkit.check_access('qa_resource_show', context, data_dict)

    res_id = p.toolkit.get_or_bust(data_dict, 'id')
    try:
        res = p.toolkit.get_action('resource_show')(context, {'id': res_id})
        archival = Archival.get_for_resource(res_id)
        qa = QA.get_for_resource(res_id)
        pkg = res.resource_group.package
        return_dict = {
            'name': pkg.name,
            'title': pkg.title,
            'id': res.id
        }
        return_dict['archival'] = archival.as_dict()
        return_dict.update(qa.as_dict())
        return return_dict

    except p.toolkit.NotAuthorized:
        if p.toolkit.config.get(u'ckan.auth.reveal_private_datasets'):
            if p.toolkit.current_user.is_authenticated:
                raise
        raise p.toolkit.ObjectNotFound
    except p.toolkit.ObjectNotFound:
        raise


@p.toolkit.side_effect_free
def qa_package_openness_show(context, data_dict):
    '''
    Returns the QA score for a package, aggregating the
    scores of its resources.
    '''
    p.toolkit.check_access('qa_package_openness_show', context, data_dict)

    dataset_id = p.toolkit.get_or_bust(data_dict, 'id')
    try:
        dataset = p.toolkit.get_action('package_show')(context, {'id': dataset_id})
        qa_objs = QA.get_for_package(dataset.id)
        qa_dict = aggregate_qa_for_a_dataset(qa_objs)
        return qa_dict
    except p.toolkit.NotAuthorized:
        if p.toolkit.config.get(u'ckan.auth.reveal_private_datasets'):
            if p.toolkit.current_user.is_authenticated:
                raise
        raise p.toolkit.ObjectNotFound
    except p.toolkit.ObjectNotFound:
        raise
