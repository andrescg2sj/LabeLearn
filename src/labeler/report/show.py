from labeler.report.querylabels import DBQuerier #find_all_labels_for_user, find_labels_exercise_loop, find_labels_user_loop


def show_all_labels(dbquerier: DBQuerier):
    all_labels = dbquerier.find_labels_user_loop()
    print("====")
    for er_path in all_labels:
        print("er_path:", er_path)
        for username in all_labels[er_path]:
            print("  %s: %s" % (username, all_labels[er_path][username]))



def show_all_labels_for_user(dbquerier: DBQuerier, username):
    labels = dbquerier.find_all_prx_labels_for_user(username)
    for exc_path in labels:
        print(exc_path," -> ", labels[exc_path])
    print("total:", len(labels))